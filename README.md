# AI Voice Detection API

A secure REST API that detects whether audio samples contain AI-generated or human speech using advanced audio signal processing techniques.

## 🎯 Features

- **Voice Detection**: Accurately classifies audio as AI-generated or human speech
- **Multi-language Support**: Works with Tamil, English, Hindi, Malayalam, and Telugu
- **Secure Authentication**: API key-based authentication
- **Local Processing**: No external API dependencies - all processing happens locally
- **High Accuracy**: Uses spectral analysis, MFCC, pitch detection, and energy analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Dependencies installed (see requirements.txt)

### Installation

```bash
# Install dependencies
cd /app/backend
pip install -r requirements.txt

# Start the server
sudo supervisorctl start backend
```

### Environment Variables

The API uses the following environment variables (in `/app/backend/.env`):

```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
VOICE_API_KEY="secure_voice_detection_api_key_2025"
```

## 📡 API Usage

### Endpoint
```
POST /api/voice-detection
```

### Authentication
Include the API key in the request header:
```
x-api-key: secure_voice_detection_api_key_2025
```

### Request Format

```json
{
  "language": "English",
  "audioFormat": "mp3",
  "audioBase64": "<Base64 encoded MP3 audio>"
}
```

**Supported Languages:**
- Tamil
- English
- Hindi
- Malayalam
- Telugu

### Response Format

**Success (200 OK):**
```json
{
  "status": "success",
  "language": "English",
  "classification": "AI_GENERATED",
  "confidenceScore": 0.85,
  "explanation": "Detected synthetic characteristics: uniform pitch, stable spectral content"
}
```

**Error (401 Unauthorized):**
```json
{
  "status": "error",
  "message": "Invalid API key or malformed request"
}
```

**Error (400 Bad Request):**
```json
{
  "status": "error",
  "message": "Only MP3 format is supported"
}
```

## 🔍 Classification

The API returns one of two classifications:

- **AI_GENERATED**: Audio exhibits patterns consistent with synthetic speech
- **HUMAN**: Audio shows natural human speech characteristics

### Detection Features

The system analyzes:
- **Spectral Features**: Centroid, rolloff, and contrast patterns
- **MFCC**: Mel-frequency cepstral coefficients for timbral analysis
- **Pitch Analysis**: Stability and variation in fundamental frequency
- **Zero-Crossing Rate**: Signal noisiness and texture
- **Energy Distribution**: Consistency and dynamics

AI-generated voices typically show:
- More uniform pitch patterns (lower standard deviation)
- Reduced spectral variation
- Consistent energy levels
- Specific timbral artifacts
- Unnatural prosody

## 📝 Example Usage

### cURL
```bash
# First, encode your MP3 file to base64
BASE64_AUDIO=$(base64 -w 0 audio.mp3)

# Make the API call
curl -X POST https://voiceproof-2.preview.emergentagent.com/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: secure_voice_detection_api_key_2025" \
  -d "{
    \"language\": \"English\",
    \"audioFormat\": \"mp3\",
    \"audioBase64\": \"$BASE64_AUDIO\"
  }"
```

### Python
```python
import requests
import base64

# Read and encode audio
with open('audio.mp3', 'rb') as f:
    audio_base64 = base64.b64encode(f.read()).decode('utf-8')

# Make request
response = requests.post(
    'https://voiceproof-2.preview.emergentagent.com/api/voice-detection',
    headers={
        'Content-Type': 'application/json',
        'x-api-key': 'secure_voice_detection_api_key_2025'
    },
    json={
        'language': 'English',
        'audioFormat': 'mp3',
        'audioBase64': audio_base64
    }
)

result = response.json()
print(f"Classification: {result['classification']}")
print(f"Confidence: {result['confidenceScore']}")
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run quick test
python3 /app/test_voice_api.py

# Run comprehensive backend tests
python3 /app/backend_test.py
```

## 📊 Technical Architecture

### Backend Stack
- **Framework**: FastAPI
- **Audio Processing**: librosa, pydub, soundfile
- **ML/Signal Processing**: scikit-learn, numpy, scipy
- **Database**: MongoDB (for potential logging/analytics)

### Audio Processing Pipeline
1. **Input**: Base64 MP3 audio
2. **Decoding**: Convert to WAV using pydub
3. **Loading**: Load with librosa at 16kHz
4. **Feature Extraction**: 
   - Spectral features (centroid, rolloff, contrast)
   - MFCCs (13 coefficients)
   - Pitch tracking
   - Zero-crossing rate
   - Energy/RMS analysis
5. **Classification**: Rule-based scoring system
6. **Output**: Classification + confidence + explanation

## 🔒 Security

- API key authentication required for all requests
- Input validation for all parameters
- Error messages don't leak system information
- No file storage (audio processed in-memory only)

## ⚡ Performance

- **Average Response Time**: < 2 seconds
- **Recommended Audio Length**: < 30 seconds
- **Processing**: Local/offline (no external API calls)
- **Concurrency**: Supports multiple simultaneous requests

## 📚 Documentation

- **API Documentation**: See `/app/API_DOCUMENTATION.md`
- **Test Results**: See `/app/test_reports/iteration_1.json`

## ⚠️ Limitations

- Only MP3 format is supported
- Input must be Base64 encoded (no file uploads or URLs)
- Audio must not be pre-processed or altered
- Detection accuracy may vary with very short audio samples (< 1 second)

## 🎓 Use Cases

- Content moderation platforms
- Authentication systems
- Media verification
- Research and analysis
- Voice assistant validation

## 📄 License

This is a proof-of-concept implementation for voice deepfake detection.

## 🤝 Support

For issues or questions, please refer to the test suite and documentation provided.

---

**Note**: This API is designed for detection purposes and should be used as part of a broader verification system. No detection system is 100% accurate.
# AiDetection_Backend-Frontend
