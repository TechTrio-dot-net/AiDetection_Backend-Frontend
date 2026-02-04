# Deploying to Railway

## Fix for "emergentintegrations" / build errors

- **Option A (current):** `emergentintegrations` was removed from `requirements.txt`. If you still see other install errors, use Option B.
- **Option B (recommended for a fast, small deploy):** In Railway service **Settings** → **Build**:
  - **Build Command:** `pip install -r requirements-railway.txt`
  - **Start Command:** `uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000}`

## Start command

Your app module is `server` (in `server.py`), not `main`. In Railway **Settings** → **Deploy** set:

**Start Command:** `uvicorn server:app --host 0.0.0.0 --port $PORT`

(or leave blank if you use the Procfile and Railway picks it up).

## Root directory

Set **Root Directory** to `backend` so the build and start run from this folder.

## Variables

Add in Railway **Variables**:

- `VOICE_API_KEY` – e.g. `secure_voice_detection_api_key_2025`
- `MONGO_URL` – your MongoDB connection string
- `CORS_ORIGINS` – e.g. `*`
