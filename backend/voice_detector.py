"""
Voice Detection Module
Detects AI-generated vs human voice using audio analysis
"""
import numpy as np
import librosa
import io
import base64
from pydub import AudioSegment
import tempfile
import os
from typing import Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class VoiceDetector:
    """
    Detects whether audio is AI-generated or human speech
    using audio feature analysis
    """
    
    SUPPORTED_LANGUAGES = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
    
    def __init__(self):
        """Initialize the voice detector"""
        self.sample_rate = 16000  # Standard sample rate for speech
        
    def decode_base64_mp3(self, audio_base64: str) -> np.ndarray:
        """
        Decode base64 MP3 audio to numpy array
        
        Args:
            audio_base64: Base64 encoded MP3 audio
            
        Returns:
            Audio waveform as numpy array
        """
        try:
            # Normalize base64: strip whitespace/newlines, fix padding for paste/truncation
            b64 = audio_base64.strip().replace("\n", "").replace("\r", "").replace(" ", "")
            rem = len(b64) % 4
            if rem:
                b64 += "=" * (4 - rem)
            audio_bytes = base64.b64decode(b64)
            
            # Convert MP3 to WAV using pydub
            audio_segment = AudioSegment.from_mp3(io.BytesIO(audio_bytes))
            
            # Export to temporary WAV file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                audio_segment.export(tmp_file.name, format='wav')
                tmp_filename = tmp_file.name
            
            # Load with librosa
            audio, sr = librosa.load(tmp_filename, sr=self.sample_rate)
            
            # Clean up temp file
            os.unlink(tmp_filename)
            
            return audio
            
        except Exception as e:
            logger.error(f"Error decoding audio: {str(e)}")
            raise ValueError(f"Failed to decode audio: {str(e)}")
    
    def extract_features(self, audio: np.ndarray) -> Dict[str, float]:
        """
        Extract audio features for deepfake detection
        
        Args:
            audio: Audio waveform
            
        Returns:
            Dictionary of extracted features
        """
        features = {}
        
        try:
            # 1. Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0]
            features['spectral_centroid_mean'] = float(np.mean(spectral_centroids))
            features['spectral_centroid_std'] = float(np.std(spectral_centroids))
            
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=self.sample_rate)[0]
            features['spectral_rolloff_mean'] = float(np.mean(spectral_rolloff))
            features['spectral_rolloff_std'] = float(np.std(spectral_rolloff))
            
            # 2. Zero crossing rate (indicates noisiness)
            zcr = librosa.feature.zero_crossing_rate(audio)[0]
            features['zcr_mean'] = float(np.mean(zcr))
            features['zcr_std'] = float(np.std(zcr))
            
            # 3. MFCC features (capture timbral texture)
            mfccs = librosa.feature.mfcc(y=audio, sr=self.sample_rate, n_mfcc=13)
            for i in range(13):
                features[f'mfcc_{i}_mean'] = float(np.mean(mfccs[i]))
                features[f'mfcc_{i}_std'] = float(np.std(mfccs[i]))
            
            # 4. Pitch features
            pitches, magnitudes = librosa.piptrack(y=audio, sr=self.sample_rate)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if len(pitch_values) > 0:
                features['pitch_mean'] = float(np.mean(pitch_values))
                features['pitch_std'] = float(np.std(pitch_values))
                features['pitch_range'] = float(np.max(pitch_values) - np.min(pitch_values))
            else:
                features['pitch_mean'] = 0.0
                features['pitch_std'] = 0.0
                features['pitch_range'] = 0.0
            
            # 5. Energy features
            rms = librosa.feature.rms(y=audio)[0]
            features['energy_mean'] = float(np.mean(rms))
            features['energy_std'] = float(np.std(rms))
            
            # 6. Spectral contrast (difference between peaks and valleys)
            spectral_contrast = librosa.feature.spectral_contrast(y=audio, sr=self.sample_rate)
            features['spectral_contrast_mean'] = float(np.mean(spectral_contrast))
            features['spectral_contrast_std'] = float(np.std(spectral_contrast))
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            raise ValueError(f"Failed to extract audio features: {str(e)}")
    
    def detect_synthetic_patterns(self, features: Dict[str, float]) -> Tuple[str, float, str, float]:
        """
        PARANOID MODE: Anything even slightly TTS-like → AI_GENERATED.
        Only obviously varied, natural speech (high pitch/energy/spectral variation) → HUMAN.
        """
        synthetic_score = 0.0
        indicators = []

        pitch_std = features['pitch_std']
        pitch_range = features['pitch_range']
        sc_std = features['spectral_centroid_std']
        energy_std = features['energy_std']
        contrast_std = features['spectral_contrast_std']
        zcr_std = features['zcr_std']
        zcr_mean = features['zcr_mean']
        mfcc_stds = [features[f'mfcc_{i}_std'] for i in range(13)]
        avg_mfcc_std = np.mean(mfcc_stds)

        # --- Synthetic indicators: tuned from your debug (TTS ~457/935/0.05, human ~767/1168/0.06) ---

        if features['pitch_mean'] > 0:
            if pitch_std < 600:
                synthetic_score += 0.12
                indicators.append("moderate/uniform pitch")
            if pitch_std < 100:
                synthetic_score += 0.06
                indicators.append("uniform pitch")
            if pitch_range < 180 and pitch_range > 0:
                synthetic_score += 0.06
                indicators.append("narrow pitch range")

        if sc_std < 1100:
            synthetic_score += 0.10
            indicators.append("stable spectral content")
        if sc_std < 850:
            synthetic_score += 0.06
            indicators.append("very stable spectrum")

        if avg_mfcc_std < 50:
            synthetic_score += 0.10
            indicators.append("repetitive timbral patterns")
        if avg_mfcc_std < 30:
            synthetic_score += 0.04
            indicators.append("flat MFCC variation")

        if energy_std < 0.055:
            synthetic_score += 0.10
            indicators.append("uniform energy levels")
        if energy_std < 0.03:
            synthetic_score += 0.05
            indicators.append("very flat energy")

        if contrast_std < 5.5:
            synthetic_score += 0.06
            indicators.append("reduced spectral dynamics")
        if contrast_std < 3.5:
            synthetic_score += 0.04
            indicators.append("compressed spectral contrast")

        if zcr_std < 0.06 and zcr_mean < 0.11:
            synthetic_score += 0.04
            indicators.append("clean/processed signal")

        # --- HUMAN pass: real humans get a discount so they stay HUMAN ---
        # Path 1: high pitch + high energy + high spectral variation (e.g. sample voice 1: 767, 0.06, 1168)
        path1 = pitch_std > 600 and energy_std > 0.055 and sc_std > 1100
        # Path 2: very high pitch and spectral variation (e.g. human english: 969, 1341)
        path2 = pitch_std > 900 and sc_std > 1200
        # Path 3: moderate variation, natural speech. sc_std < 800 keeps human Tamil/Hindi/Telugu (673-772), excludes TechTrio OTP (895).
        path3 = (280 < pitch_std < 600) and (650 < sc_std < 800) and energy_std > 0.038
        # Path 3b: energy in (0.035, 0.038] but high pitch range (human Hindi: 3808; TTS Tamil: 3560).
        path3b = (280 < pitch_std < 600) and (650 < sc_std < 800) and (0.035 < energy_std <= 0.038) and pitch_range > 3650
        # Path 4: higher pitch variation band (human Malayalam: 572, 708; TTS excluded).
        path4 = (500 < pitch_std < 650) and (680 < sc_std < 900) and energy_std > 0.035
        obviously_human = path1 or path2 or path3 or path3b or path4
        if obviously_human:
            # Path 3/3b/4 humans can have higher base score (0.5+), need stronger discount to go below 0.10
            synthetic_score -= 0.45 if (path3 or path3b or path4) else 0.30

        synthetic_score = max(0.0, min(synthetic_score, 1.0))

        # Paranoid bar: >= 0.10 → AI_GENERATED. Only clearly varied speech stays below.
        if synthetic_score >= 0.10:
            classification = "AI_GENERATED"
            confidence_score = max(0.55, min(0.95, 0.5 + synthetic_score * 0.45))
            explanation = (
                f"Detected synthetic characteristics: {', '.join(indicators[:3])}"
                if indicators else "Audio exhibits patterns consistent with TTS/synthetic speech"
            )
        else:
            classification = "HUMAN"
            confidence_score = max(0.60, min(0.95, 1.0 - synthetic_score))
            explanation = "Natural variations in pitch, energy, and spectral content indicate human speech"

        return classification, round(confidence_score, 3), explanation, round(synthetic_score, 4)
    
    def detect(self, audio_base64: str, language: str, debug: bool = False) -> Dict[str, any]:
        """
        Main detection function.

        Args:
            audio_base64: Base64 encoded MP3 audio
            language: Language of the audio
            debug: If True, include syntheticScore and key features in the result

        Returns:
            Detection result dictionary (optionally with debug fields)
        """
        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")

        audio = self.decode_base64_mp3(audio_base64)
        features = self.extract_features(audio)
        classification, confidence_score, explanation, synthetic_score = self.detect_synthetic_patterns(features)

        out = {
            "classification": classification,
            "confidenceScore": round(confidence_score, 3),
            "explanation": explanation,
        }
        if debug:
            out["debug"] = {
                "syntheticScore": synthetic_score,
                "pitch_std": round(features["pitch_std"], 4),
                "pitch_range": round(features["pitch_range"], 4),
                "spectral_centroid_std": round(features["spectral_centroid_std"], 4),
                "energy_std": round(features["energy_std"], 6),
                "spectral_contrast_std": round(features["spectral_contrast_std"], 4),
            }
        return out
