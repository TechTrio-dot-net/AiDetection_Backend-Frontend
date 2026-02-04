# AI-Generated Voice Detection – Spec Compliance

This document maps the problem statement to this project’s implementation.

---

## 1. Supported Languages (Fixed)

| Required | Implemented |
|----------|-------------|
| Tamil, English, Hindi, Malayalam, Telugu | ✅ Same five in `voice_detector.SUPPORTED_LANGUAGES` |

---

## 2. REST API Requirements

| Requirement | Implementation |
|-------------|----------------|
| Accept one MP3 at a time | ✅ Single audio per `POST /api/voice-detection` |
| Audio sent only as Base64 | ✅ Request body field `audioBase64` |
| Analyze the voice | ✅ Rule-based detector (spectral, MFCC, pitch, energy) |
| Return AI_GENERATED or HUMAN | ✅ `classification`: `"AI_GENERATED"` or `"HUMAN"` |
| JSON response | ✅ All responses are JSON |
| Protected with API Key | ✅ `x-api-key` header; 401 if missing/invalid |

---

## 3. Input Rules

| Rule | Implementation |
|------|----------------|
| Audio format: MP3 | ✅ Validated; 400 if not `audioFormat: "mp3"` |
| Input type: Base64 | ✅ Body field `audioBase64` |
| One audio per request | ✅ Single payload per request |
| Audio must not be modified | ✅ Decoded in-memory; no stored/modified copy |

---

## 4. Authentication

| Rule | Implementation |
|------|----------------|
| API Key in request headers | ✅ Header: `x-api-key` |
| Reject invalid/missing key | ✅ 401 + `{"status":"error","message":"Invalid API key or malformed request"}` |

---

## 5. Endpoint & Request

- **Endpoint:** `POST /api/voice-detection` (mount under your domain, e.g. `https://your-domain.com/api/voice-detection`).
- **Headers:** `Content-Type: application/json`, `x-api-key: YOUR_SECRET_API_KEY`
- **Body fields:** `language`, `audioFormat`, `audioBase64` (as in spec).

---

## 6. Success Response Body

| Field | Spec | Implemented |
|-------|------|-------------|
| status | success / error | ✅ `"success"` |
| language | Requested language | ✅ Echoed from request |
| classification | AI_GENERATED or HUMAN | ✅ Exactly these values |
| confidenceScore | 0.0 to 1.0 | ✅ Float in [0, 1] |
| explanation | Short reason | ✅ Text explanation |

No `voiceSource` field (spec says it is removed); this API does not return it.

---

## 7. Error Response

| Case | Spec example | Implemented |
|------|-----------------------------|-------------|
| Invalid API key | `"message": "Invalid API key or malformed request"` | ✅ Same message, 401 |
| Other client errors | `status: "error"`, `message: string` | ✅ 400/401 with same shape |
| Server error | — | ✅ 500, `"status":"error"`, generic message |

---

## 8. Classification Rules (Strict)

- **AI_GENERATED** → Synthetic / TTS / AI voice.
- **HUMAN** → Real human speech.

Only these two labels are used; no extra classification field.

---

## 9. Evaluation-Relevant Points

- **Accuracy:** Rule-based “paranoid” logic; tuned for your human vs TTS samples (all 5 languages).
- **Consistency across 5 languages:** Same detector and thresholds for all; language is only used for validation.
- **Request/response format:** Matches spec (JSON, field names, and error format).
- **Reliability & response time:** In-memory processing; typical response &lt; few seconds for normal clip length.
- **Explanation quality:** Short, non-technical explanation string for every success response.

---

## 10. Rules & Constraints

- No hard-coded results: classification is computed from audio features.
- No misuse of data: audio is not stored or logged; only decoded in memory.
- No external detection APIs: all logic is local (librosa, numpy, pydub, etc.).
- Implementation is transparent and suitable for ethical use.

---

## One-Line Summary (per spec)

This project provides a secure REST API that accepts one Base64-encoded MP3 in Tamil, English, Hindi, Malayalam, or Telugu and returns whether the voice is **AI-generated** or **Human**, with confidence and explanation, protected by an API key.
