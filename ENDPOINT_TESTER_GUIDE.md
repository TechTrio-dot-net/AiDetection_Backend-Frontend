# How to Use the Official Endpoint Tester

The validation tester needs **two things**: a **deployed API URL** and a **public audio file URL**.

---

## 1. Deploy Your API (Get a Public URL)

Your API must be reachable on the internet, not just `http://localhost:8000`. Deploy the backend to any host that gives you an HTTPS URL.

### Option A: Railway (simple, free tier)

1. Sign up at [railway.app](https://railway.app).
2. New Project → Deploy from GitHub (connect your repo) or “Empty Project”.
3. Add a service: **Root Directory** = `backend`, **Build Command** = `pip install -r requirements.txt` (or `requirements-minimal.txt`), **Start Command** = `uvicorn server:app --host 0.0.0.0 --port $PORT`.
4. In project **Variables**, set: `VOICE_API_KEY`, `MONGO_URL` (or leave default), `CORS_ORIGINS=*`.
5. Deploy; Railway will give a URL like `https://your-app.railway.app`. Your endpoint is:  
   **`https://your-app.railway.app/api/voice-detection`**

### Option B: Render

1. Sign up at [render.com](https://render.com).
2. New → Web Service → connect repo.
3. **Root Directory**: `backend`. **Build**: `pip install -r requirements.txt`. **Start**: `uvicorn server:app --host 0.0.0.0 --port $PORT`.
4. Add env vars: `VOICE_API_KEY`, etc.
5. Your endpoint: **`https://your-service.onrender.com/api/voice-detection`**

### Option C: Fly.io / PythonAnywhere / your own VPS

- Run the same FastAPI app and expose it on a public URL. The tester only needs:  
  **`POST <your-base-url>/api/voice-detection`** with JSON body and **`x-api-key`** header.

Use that **full API endpoint URL** in the tester’s “API endpoint URL” field.

---

## 2. Get a Public Audio File URL

The tester says: *“Provide a valid audio file URL pointing to an MP3 voice sample.”*

So the tester will **fetch the MP3 from a URL** (then likely send it as Base64 to your API). You need to put an MP3 file at a **public URL** that returns the file when opened in a browser or requested with GET.

### Option A: GitHub (if repo is public)

1. Push an MP3 (e.g. from your `audio/` folder) to your repo.
2. Open the file on GitHub → **Raw**.
3. Copy the URL. It will look like:  
   `https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/audio/sample%20voice%201.mp3`  
   Use this as the **audio file URL** in the tester.

### Option B: File hosting (no code)

- **[file.io](https://www.file.io)** or **[transfer.sh](https://transfer.sh)**: upload the MP3, use the link they give you (check that the link returns the file; some are one-time).
- **Google Drive**: Upload MP3 → Share → “Anyone with the link” → get link. For direct file URL you may need to use the “direct link” format (e.g. `https://drive.google.com/uc?export=download&id=FILE_ID`).
- **Dropbox**: Upload → Share link → change `?dl=0` to `?dl=1` at the end for direct download URL.

### Option C: Your own server

- If you deploy a small static server or put the file in the same app (e.g. under `/static/sample.mp3`), the audio URL would be something like:  
  `https://your-domain.com/static/sample.mp3`

Use this **audio file URL** in the tester’s “audio file URL” field.

---

## 3. Fill the Tester Form

| Field | What to enter |
|-------|----------------|
| **API endpoint URL** | Your **full** detection endpoint, e.g. `https://your-app.railway.app/api/voice-detection` |
| **Authorization / API key** | The value you set for `VOICE_API_KEY` (e.g. `secure_voice_detection_api_key_2025`). The tester should send it in the **`x-api-key`** header. |
| **Short message** | Any note, e.g. “Test with English sample” |
| **Audio file URL** | The **public MP3 URL** from step 2 (e.g. GitHub raw or file.io link) |

Then click **Test Endpoint**. The tester will call your API (and may fetch your MP3 URL and send it as Base64). Your API should respond with JSON like:

```json
{
  "status": "success",
  "language": "English",
  "classification": "HUMAN",
  "confidenceScore": 0.95,
  "explanation": "Natural variations in pitch, energy, and spectral content indicate human speech"
}
```

---

## 4. If You Don’t Have a Repo Yet (Quick Audio URL)

1. Create a **new public GitHub repo**.
2. Upload one MP3 (e.g. `sample.mp3`) and commit.
3. Open the file in the repo → click **Raw** → copy the URL. That is your **audio file URL** for the tester.

You don’t “upload” the API itself in the tester — you **deploy** the API to a host (Railway/Render/etc.) and then **paste** that deployed URL and your audio file URL into the tester form.
