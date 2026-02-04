#!/bin/bash
# Test all MP3s in audio/ with the voice-detection API (macOS-friendly).
# Usage: ./test_all_audio.sh   (backend must be running on http://localhost:8000)

set -e
AUDIO_DIR="/Users/adarshsharma/Downloads/AiVoiceDetection-main/audio"
API_URL="http://localhost:8000/api/voice-detection"
API_KEY="secure_voice_detection_api_key_2025"

cd "/Users/adarshsharma/Downloads/AiVoiceDetection-main"

echo "=============================================="
echo "Voice Detection – testing all files in audio/"
echo "=============================================="

# file path (relative to audio/) | language
while IFS= read -r -d '' f; do
  name="$(basename "$f")"
  # Infer language from filename/content (edit if needed)
  if [[ "$name" == *"Tamil"* ]] || [[ "$name" == *"ஐந்நூற"* ]]; then
    lang="Tamil"
  elif [[ "$name" == *"हू"* ]] || [[ "$name" == *"नमस्ते"* ]]; then
    lang="Hindi"
  elif [[ "$name" == *"ఉన్నారు"* ]] || [[ "$name" == *"టెక"* ]]; then
    lang="Telugu"
  elif [[ "$name" == *"സുഖമാണോ"* ]] || [[ "$name" == *"ടെക്ട്ര"* ]]; then
    lang="Malayalam"
  else
    lang="English"
  fi
  echo ""
  echo ">>> $name (language: $lang)"
  BASE64_AUDIO=$(base64 -i "$f" | tr -d '\n')
  curl -s -X POST "$API_URL" \
    -H "Content-Type: application/json" \
    -H "x-api-key: $API_KEY" \
    -d "{\"language\": \"$lang\", \"audioFormat\": \"mp3\", \"audioBase64\": \"${BASE64_AUDIO}\"}" | python3 -c "
import sys, json
try:
  d = json.load(sys.stdin)
  if d.get('status') == 'success':
    print('  Classification:', d.get('classification'))
    print('  Confidence:', d.get('confidenceScore'))
    ex = d.get('explanation', '')
    print('  Explanation:', ex[:150] + '...' if len(ex) > 150 else ex)
  else:
    print('  Error:', d.get('message', d))
except Exception as e:
  print('  Parse error:', e)
"
done < <(find "$AUDIO_DIR" -maxdepth 1 -name "*.mp3" -print0 | sort -z)

echo ""
echo "=============================================="
echo "Done."
echo "=============================================="
