# AI-Generated Voice Detection API

## Overview
REST API that detects whether a given voice sample is AI-generated or spoken by a real human.

## Supported Languages
- Tamil
- English
- Hindi
- Malayalam
- Telugu

## Authentication
All requests require an API key via header:
```
x-api-key: secure_voice_detection_api_key_2025
```

## API Endpoint

### POST /api/voice-detection

Analyzes an audio sample and determines if it's AI-generated or human speech.

#### Request Format
```json
{
  "language": "English",
  "audioFormat": "mp3",
  "audioBase64": "<Base64 encoded MP3 audio>"
}
```

#### Success Response (200 OK)
```json
{
  "status": "success",
  "language": "English",
  "classification": "AI_GENERATED",
  "confidenceScore": 0.85,
  "explanation": "Detected synthetic characteristics: uniform pitch, stable spectral content"
}
```

#### Error Response (401 Unauthorized)
```json
{
  "status": "error",
  "message": "Invalid API key or malformed request"
}
```

#### Error Response (400 Bad Request)
```json
{
  "status": "error",
  "message": "Only MP3 format is supported"
}
```

## Classification Types
- `AI_GENERATED`: Audio is detected as synthetic/AI-generated speech
- `HUMAN`: Audio is detected as natural human speech

## Detection Method
The API uses advanced audio signal processing techniques including:
- Spectral feature analysis (centroid, rolloff, contrast)
- MFCC (Mel-frequency cepstral coefficients) pattern recognition
- Pitch stability and variation analysis
- Zero-crossing rate examination
- Energy distribution analysis

AI-generated voices typically exhibit:
- More uniform pitch patterns
- Reduced spectral variation
- Consistent energy levels
- Specific timbral artifacts
- Unnatural prosody patterns

## Usage Examples

### cURL
```bash
curl -X POST https://voiceproof-2.preview.emergentagent.com/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: secure_voice_detection_api_key_2025" \
  -d '{
    "language": "English",
    "audioFormat": "mp3",
    "audioBase64": "SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA..."
  }'
```

### Python
```python
import requests
import base64

# Read and encode audio file
with open('audio.mp3', 'rb') as f:
    audio_base64 = base64.b64encode(f.read()).decode('utf-8')

# Make API request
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
print(f"Explanation: {result['explanation']}")
```

### JavaScript
```javascript
const fs = require('fs');

// Read and encode audio file
const audioBuffer = fs.readFileSync('audio.mp3');
const audioBase64 = audioBuffer.toString('base64');

// Make API request
fetch('https://voiceproof-2.preview.emergentagent.com/api/voice-detection', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'x-api-key': 'secure_voice_detection_api_key_2025'
  },
  body: JSON.stringify({
    language: 'English',
    audioFormat: 'mp3',
    audioBase64: audioBase64
  })
})
.then(response => response.json())
.then(data => {
  console.log('Classification:', data.classification);
  console.log('Confidence:', data.confidenceScore);
  console.log('Explanation:', data.explanation);
});
```

## Input Constraints
- **Format**: MP3 only
- **Input method**: Base64 encoded string only (no file uploads or URLs)
- **Languages**: One of: Tamil, English, Hindi, Malayalam, Telugu
- **Audio**: Must not be altered except for decoding required for inference

## Performance
- Average response time: < 2 seconds for typical audio samples
- Maximum audio duration: Recommended < 30 seconds for optimal performance

## Error Codes
- `200`: Success
- `400`: Bad request (invalid format, unsupported language, malformed data)
- `401`: Unauthorized (missing or invalid API key)
- `500`: Internal server error

## Notes
- The API uses local/offline detection (no external API dependencies)
- Detection accuracy prioritized over speed
- Confidence scores range from 0.0 to 1.0
- Works consistently across all supported languages
