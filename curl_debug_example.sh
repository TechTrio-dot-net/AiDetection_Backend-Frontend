#!/bin/bash
# Example: run voice-detection with debug (syntheticScore + features in response).
# Usage: ./curl_debug_example.sh   (run from project root; backend must be running)

cd "/Users/adarshsharma/Downloads/AiVoiceDetection-main"

# Hindi TTS file – with debug header on same curl invocation
BASE64_AUDIO=$(base64 -i "audio/नमस्ते, मैं टेक्ट्रायो ऑटोमेशन से आदर्श बोल रहा हू.mp3" | tr -d '\n')
curl -s -X POST http://localhost:8000/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: secure_voice_detection_api_key_2025" \
  -H "x-debug: true" \
  -d "{\"language\": \"Hindi\", \"audioFormat\": \"mp3\", \"audioBase64\": \"${BASE64_AUDIO}\"}"

echo ""
