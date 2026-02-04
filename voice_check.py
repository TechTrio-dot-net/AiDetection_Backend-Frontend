#!/usr/bin/env python3
"""
Voice detection CLI – pretty console output.
Usage: python3 voice_check.py <audio.mp3> [language]
       python3 voice_check.py audio/sample\ voice\ 1.mp3 English
"""
import os
import requests
import base64
import sys

API_URL = os.environ.get("API_URL", "http://localhost:8000/api/voice-detection")
API_KEY = os.environ.get("API_KEY", "secure_voice_detection_api_key_2025")
LANGUAGES = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 voice_check.py <audio.mp3> [language]")
        print(f"Languages: {', '.join(LANGUAGES)}")
        sys.exit(1)

    path = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else "English"

    try:
        with open(path, "rb") as f:
            audio_base64 = base64.b64encode(f.read()).decode("utf-8")
    except FileNotFoundError:
        print(f"Error: File not found: {path}")
        sys.exit(1)

    headers = {
        "Content-Type": "application/json",
        "x-api-key": API_KEY,
        "x-debug": "true",
    }
    payload = {
        "language": language,
        "audioFormat": "mp3",
        "audioBase64": audio_base64,
    }

    try:
        r = requests.post(API_URL, json=payload, headers=headers, timeout=30)
        data = r.json()
    except requests.exceptions.ConnectionError:
        print(f"Error: Cannot reach backend at {API_URL}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    if data.get("status") != "success":
        print("API Error:", data.get("message", data))
        sys.exit(1)

    # Pretty console output
    width = 50
    line = "─" * width
    classification = data.get("classification", "")
    confidence = data.get("confidenceScore", 0)
    explanation = data.get("explanation", "")

    if classification == "AI_GENERATED":
        result_icon = "🤖"
        result_text = "AI / Synthetic"
    else:
        result_icon = "👤"
        result_text = "Human"

    print()
    print("┌" + line + "┐")
    print("│  VOICE DETECTION RESULT".ljust(width + 1) + "│")
    print("├" + line + "┤")
    file_display = path if len(path) <= width - 12 else "..." + path[-(width - 15) :]
    print(f"│  File:     {file_display}".ljust(width + 1) + "│")
    print(f"│  Language: {language}".ljust(width + 1) + "│")
    print("├" + line + "┤")
    print(f"│  {result_icon} Result:   {result_text}".ljust(width + 1) + "│")
    print(f"│  Confidence: {confidence:.0%}".ljust(width + 1) + "│")
    print("├" + line + "┤")
    # Wrap explanation to width
    chunk = width - 4
    for i in range(0, len(explanation), chunk):
        part = explanation[i : i + chunk]
        print(f"│  {part}".ljust(width + 1) + "│")
    print("└" + line + "┘")

    if "debug" in data:
        d = data["debug"]
        print()
        print("  Debug (synthetic score & features):")
        print("  " + "─" * 40)
        print(f"  syntheticScore:       {d.get('syntheticScore', '')}")
        print(f"  pitch_std:            {d.get('pitch_std', '')}")
        print(f"  pitch_range:          {d.get('pitch_range', '')}")
        print(f"  spectral_centroid_std: {d.get('spectral_centroid_std', '')}")
        print(f"  energy_std:           {d.get('energy_std', '')}")
        print(f"  spectral_contrast_std: {d.get('spectral_contrast_std', '')}")
        print()

    print()


if __name__ == "__main__":
    main()
