#!/usr/bin/env python3
"""
Quick Example: Using the Voice Detection API
This script demonstrates how to use the API with real audio files
"""
import requests
import base64
import sys

# API Configuration
API_URL = "https://voiceproof-2.preview.emergentagent.com/api/voice-detection"
API_KEY = "secure_voice_detection_api_key_2025"

def detect_voice(audio_file_path, language="English"):
    """
    Detect if an audio file contains AI-generated or human voice
    
    Args:
        audio_file_path: Path to MP3 audio file
        language: One of: Tamil, English, Hindi, Malayalam, Telugu
    
    Returns:
        dict: API response with classification results
    """
    try:
        # Read and encode audio file
        with open(audio_file_path, 'rb') as audio_file:
            audio_bytes = audio_file.read()
            audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        # Prepare request
        headers = {
            "Content-Type": "application/json",
            "x-api-key": API_KEY
        }
        
        payload = {
            "language": language,
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }
        
        # Make API call
        response = requests.post(API_URL, json=payload, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {
                "status": "error",
                "message": f"API returned status {response.status_code}: {response.text}"
            }
    
    except FileNotFoundError:
        return {
            "status": "error",
            "message": f"Audio file not found: {audio_file_path}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error: {str(e)}"
        }

def main():
    """Example usage"""
    if len(sys.argv) < 2:
        print("Usage: python3 example_usage.py <audio_file.mp3> [language]")
        print("\nSupported languages: Tamil, English, Hindi, Malayalam, Telugu")
        print("\nExample:")
        print("  python3 example_usage.py sample_voice.mp3 English")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else "English"
    
    print(f"\n{'='*60}")
    print(f"Voice Detection API - Example Usage")
    print(f"{'='*60}")
    print(f"\nAudio File: {audio_file}")
    print(f"Language: {language}")
    print(f"\nAnalyzing...")
    
    # Detect voice
    result = detect_voice(audio_file, language)
    
    # Display results
    print(f"\n{'='*60}")
    print("Results:")
    print(f"{'='*60}")
    
    if result["status"] == "success":
        print(f"\n✓ Classification: {result['classification']}")
        print(f"✓ Confidence Score: {result['confidenceScore']}")
        print(f"✓ Language: {result['language']}")
        print(f"\nExplanation:")
        print(f"  {result['explanation']}")
        
        # Interpretation
        print(f"\n{'='*60}")
        if result['classification'] == 'AI_GENERATED':
            print("⚠️  This audio appears to be AI-generated or synthetic.")
        else:
            print("✓ This audio appears to be human speech.")
        print(f"{'='*60}\n")
    else:
        print(f"\n✗ Error: {result['message']}\n")

if __name__ == "__main__":
    main()
