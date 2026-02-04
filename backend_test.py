#!/usr/bin/env python3
"""
Comprehensive Backend Test Suite for Voice Detection API
Tests all endpoints, authentication, error handling, and edge cases
"""
import requests
import json
import base64
import numpy as np
from scipy.io import wavfile
import io
from pydub import AudioSegment
import sys
from datetime import datetime

class VoiceDetectionAPITester:
    def __init__(self):
        # Get backend URL from frontend .env
        with open('/app/frontend/.env') as f:
            for line in f:
                if 'REACT_APP_BACKEND_URL' in line:
                    self.base_url = line.split('=')[1].strip().strip('"')
                    break
        
        self.api_key = "secure_voice_detection_api_key_2025"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            status = "✓ PASS"
        else:
            status = "✗ FAIL"
        
        result = {
            "test": name,
            "status": status,
            "success": success,
            "details": details
        }
        self.test_results.append(result)
        print(f"{status}: {name}")
        if details:
            print(f"    {details}")

    def generate_synthetic_audio(self, duration=2, sample_rate=16000):
        """Generate synthetic audio for testing"""
        # Generate sine wave with harmonics (simulates synthetic voice)
        t = np.linspace(0, duration, int(sample_rate * duration))
        frequency = 440  # A4 note
        
        audio_data = np.sin(2 * np.pi * frequency * t)
        audio_data += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)
        audio_data += 0.15 * np.sin(2 * np.pi * frequency * 3 * t)
        
        # Normalize and convert to 16-bit PCM
        audio_data = audio_data / np.max(np.abs(audio_data))
        audio_data = (audio_data * 32767).astype(np.int16)
        
        return self.convert_to_mp3_base64(audio_data, sample_rate)

    def generate_human_like_audio(self, duration=2, sample_rate=16000):
        """Generate more human-like audio with variations"""
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # More complex waveform with pitch variations
        base_freq = 200 + 50 * np.sin(2 * np.pi * 0.5 * t)  # Varying pitch
        audio_data = np.sin(2 * np.pi * base_freq * t)
        
        # Add formants and noise for more human-like characteristics
        audio_data += 0.4 * np.sin(2 * np.pi * base_freq * 2.5 * t)
        audio_data += 0.2 * np.sin(2 * np.pi * base_freq * 4.2 * t)
        
        # Add some noise
        noise = np.random.normal(0, 0.05, len(audio_data))
        audio_data += noise
        
        # Add amplitude variations
        envelope = 0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t)
        audio_data *= envelope
        
        # Normalize and convert to 16-bit PCM
        audio_data = audio_data / np.max(np.abs(audio_data))
        audio_data = (audio_data * 32767).astype(np.int16)
        
        return self.convert_to_mp3_base64(audio_data, sample_rate)

    def convert_to_mp3_base64(self, audio_data, sample_rate):
        """Convert audio array to MP3 base64"""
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
        return base64.b64encode(mp3_io.read()).decode('utf-8')

    def test_authentication(self):
        """Test API authentication scenarios"""
        print(f"\n{'='*60}")
        print("TESTING AUTHENTICATION")
        print(f"{'='*60}")
        
        audio_base64 = self.generate_synthetic_audio()
        url = f"{self.base_url}/api/voice-detection"
        
        # Test 1: No API key
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        })
        
        success = response.status_code == 401
        self.log_test("No API key rejection", success, 
                     f"Status: {response.status_code}, Expected: 401")
        
        # Test 2: Invalid API key
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }, headers={"x-api-key": "invalid_key"})
        
        success = response.status_code == 401
        self.log_test("Invalid API key rejection", success,
                     f"Status: {response.status_code}, Expected: 401")
        
        # Test 3: Valid API key
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }, headers={"x-api-key": self.api_key})
        
        success = response.status_code == 200
        self.log_test("Valid API key acceptance", success,
                     f"Status: {response.status_code}, Expected: 200")

    def test_supported_languages(self):
        """Test all supported languages"""
        print(f"\n{'='*60}")
        print("TESTING SUPPORTED LANGUAGES")
        print(f"{'='*60}")
        
        languages = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
        audio_base64 = self.generate_synthetic_audio()
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        for language in languages:
            response = requests.post(url, json={
                "language": language,
                "audioFormat": "mp3",
                "audioBase64": audio_base64
            }, headers=headers)
            
            success = response.status_code == 200
            if success:
                result = response.json()
                details = f"Classification: {result.get('classification')}, Confidence: {result.get('confidenceScore')}"
            else:
                details = f"Status: {response.status_code}, Response: {response.text[:100]}"
            
            self.log_test(f"Language support: {language}", success, details)

    def test_unsupported_language(self):
        """Test unsupported language rejection"""
        print(f"\n{'='*60}")
        print("TESTING UNSUPPORTED LANGUAGE")
        print(f"{'='*60}")
        
        audio_base64 = self.generate_synthetic_audio()
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        response = requests.post(url, json={
            "language": "French",  # Unsupported language
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }, headers=headers)
        
        success = response.status_code == 400
        if success and response.status_code == 400:
            result = response.json()
            details = f"Message: {result.get('message', 'No message')}"
        else:
            details = f"Status: {response.status_code}, Expected: 400"
        
        self.log_test("Unsupported language rejection", success, details)

    def test_audio_format_validation(self):
        """Test audio format validation"""
        print(f"\n{'='*60}")
        print("TESTING AUDIO FORMAT VALIDATION")
        print(f"{'='*60}")
        
        audio_base64 = self.generate_synthetic_audio()
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        # Test unsupported format
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "wav",  # Unsupported format
            "audioBase64": audio_base64
        }, headers=headers)
        
        success = response.status_code == 400
        if success:
            result = response.json()
            details = f"Message: {result.get('message', 'No message')}"
        else:
            details = f"Status: {response.status_code}, Expected: 400"
        
        self.log_test("Unsupported audio format rejection", success, details)

    def test_response_format(self):
        """Test response format validation"""
        print(f"\n{'='*60}")
        print("TESTING RESPONSE FORMAT")
        print(f"{'='*60}")
        
        audio_base64 = self.generate_synthetic_audio()
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": audio_base64
        }, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            required_fields = ["status", "language", "classification", "confidenceScore", "explanation"]
            
            # Check all required fields exist
            missing_fields = [field for field in required_fields if field not in result]
            success = len(missing_fields) == 0
            
            if success:
                details = f"All required fields present: {', '.join(required_fields)}"
            else:
                details = f"Missing fields: {', '.join(missing_fields)}"
            
            self.log_test("Response contains all required fields", success, details)
            
            # Check field types and values
            if success:
                # Check status
                status_valid = result.get("status") == "success"
                self.log_test("Status field is 'success'", status_valid, 
                             f"Status: {result.get('status')}")
                
                # Check language
                lang_valid = result.get("language") == "English"
                self.log_test("Language field matches request", lang_valid,
                             f"Language: {result.get('language')}")
                
                # Check classification
                classification = result.get("classification")
                class_valid = classification in ["AI_GENERATED", "HUMAN"]
                self.log_test("Classification is valid", class_valid,
                             f"Classification: {classification}")
                
                # Check confidence score
                confidence = result.get("confidenceScore")
                conf_valid = isinstance(confidence, (int, float)) and 0.0 <= confidence <= 1.0
                self.log_test("Confidence score is valid", conf_valid,
                             f"Confidence: {confidence} (type: {type(confidence)})")
                
                # Check explanation
                explanation = result.get("explanation")
                exp_valid = isinstance(explanation, str) and len(explanation) > 0
                self.log_test("Explanation is present and non-empty", exp_valid,
                             f"Explanation length: {len(explanation) if explanation else 0}")
        else:
            self.log_test("Response format validation", False,
                         f"Request failed with status: {response.status_code}")

    def test_invalid_base64(self):
        """Test invalid base64 audio handling"""
        print(f"\n{'='*60}")
        print("TESTING INVALID BASE64 HANDLING")
        print(f"{'='*60}")
        
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        # Test invalid base64
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": "invalid_base64_data!!!"
        }, headers=headers)
        
        success = response.status_code in [400, 500]  # Should return error
        details = f"Status: {response.status_code}, Response: {response.text[:100]}"
        self.log_test("Invalid base64 handling", success, details)

    def test_empty_audio(self):
        """Test empty audio handling"""
        print(f"\n{'='*60}")
        print("TESTING EMPTY AUDIO HANDLING")
        print(f"{'='*60}")
        
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        # Test empty base64
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": ""
        }, headers=headers)
        
        success = response.status_code in [400, 500]  # Should return error
        details = f"Status: {response.status_code}, Response: {response.text[:100]}"
        self.log_test("Empty audio handling", success, details)

    def test_different_audio_types(self):
        """Test different types of audio (synthetic vs human-like)"""
        print(f"\n{'='*60}")
        print("TESTING DIFFERENT AUDIO TYPES")
        print(f"{'='*60}")
        
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        # Test synthetic audio
        synthetic_audio = self.generate_synthetic_audio()
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": synthetic_audio
        }, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            classification = result.get("classification")
            confidence = result.get("confidenceScore")
            details = f"Classification: {classification}, Confidence: {confidence}"
            self.log_test("Synthetic audio detection", True, details)
        else:
            self.log_test("Synthetic audio detection", False, 
                         f"Status: {response.status_code}")
        
        # Test human-like audio
        human_audio = self.generate_human_like_audio()
        response = requests.post(url, json={
            "language": "English",
            "audioFormat": "mp3",
            "audioBase64": human_audio
        }, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            classification = result.get("classification")
            confidence = result.get("confidenceScore")
            details = f"Classification: {classification}, Confidence: {confidence}"
            self.log_test("Human-like audio detection", True, details)
        else:
            self.log_test("Human-like audio detection", False,
                         f"Status: {response.status_code}")

    def test_malformed_requests(self):
        """Test malformed request handling"""
        print(f"\n{'='*60}")
        print("TESTING MALFORMED REQUESTS")
        print(f"{'='*60}")
        
        url = f"{self.base_url}/api/voice-detection"
        headers = {"Content-Type": "application/json", "x-api-key": self.api_key}
        
        # Test missing fields
        test_cases = [
            ({}, "Empty request body"),
            ({"language": "English"}, "Missing audioFormat and audioBase64"),
            ({"audioFormat": "mp3"}, "Missing language and audioBase64"),
            ({"audioBase64": "test"}, "Missing language and audioFormat"),
            ({"language": "English", "audioFormat": "mp3"}, "Missing audioBase64"),
        ]
        
        for payload, description in test_cases:
            response = requests.post(url, json=payload, headers=headers)
            success = response.status_code in [400, 422]  # Should return validation error
            details = f"Status: {response.status_code}, Description: {description}"
            self.log_test(f"Malformed request: {description}", success, details)

    def run_all_tests(self):
        """Run all test suites"""
        print(f"\n{'='*80}")
        print(f"VOICE DETECTION API - COMPREHENSIVE BACKEND TESTING")
        print(f"Backend URL: {self.base_url}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
        
        # Run all test suites
        self.test_authentication()
        self.test_supported_languages()
        self.test_unsupported_language()
        self.test_audio_format_validation()
        self.test_response_format()
        self.test_invalid_base64()
        self.test_empty_audio()
        self.test_different_audio_types()
        self.test_malformed_requests()
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"TEST SUMMARY")
        print(f"{'='*80}")
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print(f"\nFAILED TESTS:")
            for test in failed_tests:
                print(f"  ✗ {test['test']}: {test['details']}")
        
        print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = VoiceDetectionAPITester()
    success = tester.run_all_tests()
    
    # Return appropriate exit code
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())