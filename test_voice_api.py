#!/usr/bin/env python3
"""
Test script for voice detection API
Generates a simple test audio and tests the API
"""
import base64
import requests
import json
import numpy as np
from scipy.io import wavfile
import io
from pydub import AudioSegment
import os

# Get backend URL
with open('/app/frontend/.env') as f:
    for line in f:
        if 'REACT_APP_BACKEND_URL' in line:
            BACKEND_URL = line.split('=')[1].strip().strip('"')
            break

API_KEY = "secure_voice_detection_api_key_2025"

def generate_test_audio():
    """Generate a simple synthetic audio for testing"""
    # Generate 2 seconds of audio at 16000 Hz
    duration = 2
    sample_rate = 16000
    frequency = 440  # A4 note
    
    # Generate sine wave (simulating synthetic voice)
    t = np.linspace(0, duration, int(sample_rate * duration))
    audio_data = np.sin(2 * np.pi * frequency * t)
    
    # Add some harmonics to make it sound more voice-like
    audio_data += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)
    audio_data += 0.15 * np.sin(2 * np.pi * frequency * 3 * t)
    
    # Normalize
    audio_data = audio_data / np.max(np.abs(audio_data))
    
    # Convert to 16-bit PCM
    audio_data = (audio_data * 32767).astype(np.int16)
    
    # Save to WAV first
    wav_io = io.BytesIO()
    wavfile.write(wav_io, sample_rate, audio_data)
    wav_io.seek(0)
    
    # Convert to MP3
    audio_segment = AudioSegment.from_wav(wav_io)
    mp3_io = io.BytesIO()
    audio_segment.export(mp3_io, format='mp3')
    mp3_io.seek(0)
    
    # Encode to base64
    audio_base64 = base64.b64encode(mp3_io.read()).decode('utf-8')
    
    return audio_base64

def test_voice_detection(language="English"):
    """Test the voice detection API"""
    print(f"\n{'='*60}")
    print(f"Testing Voice Detection API")
    print(f"{'='*60}")
    
    # Generate test audio
    print("\n1. Generating test audio...")
    audio_base64 = generate_test_audio()
    print(f"   ✓ Generated {len(audio_base64)} bytes of base64 audio")
    
    # Prepare request
    url = f"{BACKEND_URL}/api/voice-detection"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": API_KEY
    }
    payload = {
        "language": language,
        "audioFormat": "mp3",
        "audioBase64": audio_base64
    }
    
    # Test API
    print(f"\n2. Testing API endpoint: {url}")
    print(f"   Language: {language}")
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"\n3. Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(json.dumps(result, indent=2))
        else:
            print(f"\n✗ ERROR!")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"\n✗ EXCEPTION: {str(e)}")
        
    print(f"\n{'='*60}\n")

def test_authentication():
    """Test API authentication"""
    print(f"\n{'='*60}")
    print(f"Testing API Authentication")
    print(f"{'='*60}")
    
    audio_base64 = generate_test_audio()
    url = f"{BACKEND_URL}/api/voice-detection"
    
    # Test without API key
    print("\n1. Testing without API key...")
    response = requests.post(url, json={
        "language": "English",
        "audioFormat": "mp3",
        "audioBase64": audio_base64
    })
    
    if response.status_code == 401:
        print("   ✓ Correctly rejected (401)")
    else:
        print(f"   ✗ Unexpected status: {response.status_code}")
    
    # Test with wrong API key
    print("\n2. Testing with wrong API key...")
    response = requests.post(url, json={
        "language": "English",
        "audioFormat": "mp3",
        "audioBase64": audio_base64
    }, headers={"x-api-key": "wrong_key"})
    
    if response.status_code == 401:
        print("   ✓ Correctly rejected (401)")
    else:
        print(f"   ✗ Unexpected status: {response.status_code}")
    
    print(f"\n{'='*60}\n")

def test_all_languages():
    """Test all supported languages"""
    print(f"\n{'='*60}")
    print(f"Testing All Supported Languages")
    print(f"{'='*60}")
    
    languages = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
    audio_base64 = generate_test_audio()
    
    url = f"{BACKEND_URL}/api/voice-detection"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": API_KEY
    }
    
    for lang in languages:
        print(f"\nTesting {lang}...")
        response = requests.post(url, json={
            "language": lang,
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ {result['classification']} (confidence: {result['confidenceScore']})")
        else:
            print(f"   ✗ Failed with status {response.status_code}")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    # Run tests
    test_authentication()
    test_voice_detection("English")
    test_all_languages()
    
    print("\n✓ All tests completed!")
