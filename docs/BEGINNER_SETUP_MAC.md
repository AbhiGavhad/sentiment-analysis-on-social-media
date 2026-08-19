# Beginner Guide: Run This Project on MacBook (From Scratch)

This guide assumes you have **never run a coding project before**. Follow every step in order.

---

## What You Are Running

This project has **two parts** that must run at the same time:

| Part | What it does | URL |
|------|--------------|-----|
| **Backend** (Python) | ML + API + database | http://localhost:8000 |
| **Frontend** (React) | Website you click in browser | http://localhost:5173 |

You need **2 Terminal windows** open — one for backend, one for frontend.

---

## Step 0: Install Required Software

### A) Install Python (if needed)

1. Open **Terminal** (Press `Cmd + Space`, type `Terminal`, press Enter)
2. Run:

```bash
python3 --version
```

You should see something like `Python 3.10` or higher. If you get an error:

- Download Python from https://www.python.org/downloads/
- Install it (check **"Add Python to PATH"** if shown)
- Close and reopen Terminal, run `python3 --version` again

### B) Install Node.js (REQUIRED for the website)

Your Mac currently needs Node.js to run the frontend.

1. Go to https://nodejs.org/
2. Download the **LTS** version (recommended for most users)
3. Run the installer (.pkg file) — click Continue through all steps
4. **Close Terminal completely** and open a new Terminal window
5. Verify:

```bash
node --version
npm --version
```

Both should print version numbers (e.g. `v20.x.x` and `10.x.x`).

> **If `node` or `npm` says "command not found"** after installing, restart your Mac once.

---

## Step 1: Open the Project Folder

In Terminal, run:

```bash
cd ~/Programming/sentiment-analysis-social-media
```

Check you are in the right place:

```bash
ls
```

You should see folders: `backend`, `frontend`, `docs`, `scripts`

---

## Step 2: Backend Setup (One Time Only)

Copy and paste these commands **one block at a time**:

```bash
cd ~/Programming/sentiment-analysis-social-media/backend
```

```bash
python3 -m venv venv
```

```bash
source venv/bin/activate
```

After `source venv/bin/activate`, your prompt should show `(venv)` at the start — that means the virtual environment is active.

```bash
pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

This may take 2–5 minutes (downloads ML libraries).

Train the ML model (one time):

```bash
python -m app.ml.train_model --data data/sample_dataset.csv
```

You should see `Accuracy: 0.xxxx` and `Model saved to ...` at the end.

---

## Step 3: Frontend Setup (One Time Only)

Open a **new** Terminal tab (`Cmd + T`) or window, then run:

```bash
cd ~/Programming/sentiment-analysis-social-media/frontend
```

```bash
npm install
```

This may take 1–3 minutes.

Create the environment file:

```bash
cp .env.example .env
```

---

## Step 4: Start the Backend (Terminal 1)

Use **Terminal window 1**:

```bash
cd ~/Programming/sentiment-analysis-social-media/backend
source venv/bin/activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Success looks like:**

```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Leave this Terminal running.** Do not close it.

Test in browser: open http://localhost:8000/docs — you should see the API documentation page.

---

## Step 5: Start the Frontend (Terminal 2)

Use **Terminal window 2** (backend must still be running in window 1):

```bash
cd ~/Programming/sentiment-analysis-social-media/frontend
npm run dev
```

**Success looks like:**

```
  VITE v5.x.x  ready in xxx ms
  ➜  Local:   http://localhost:5173/
```

Open in browser: **http://localhost:5173**

You should see the Sentiment Analysis home page.

---

## Step 6: Try the App

1. Click **Live Analysis** in the navbar
2. Type: `I love this project!`
3. Click **Analyze Sentiment**
4. You should see 😊 Positive with a confidence score
5. Click **Dashboard** — charts and stats should update

Optional — add demo data for charts:

```bash
# In a 3rd Terminal (backend must be running)
cd ~/Programming/sentiment-analysis-social-media
chmod +x scripts/seed-demo.sh
./scripts/seed-demo.sh
```

Then refresh the Dashboard page.

---

## Quick Reference (Every Time You Open the Project)

**Terminal 1 — Backend:**

```bash
cd ~/Programming/sentiment-analysis-social-media/backend
source venv/bin/activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend:**

```bash
cd ~/Programming/sentiment-analysis-social-media/frontend
npm run dev
```

**Browser:** http://localhost:5173

---

## Common Problems & Fixes

### 1. `command not found: npm` or `node`

**Cause:** Node.js is not installed.

**Fix:** Install from https://nodejs.org/ (LTS), restart Terminal, try again.

---

### 2. `command not found: uvicorn`

**Cause:** Virtual environment not activated.

**Fix:**

```bash
cd ~/Programming/sentiment-analysis-social-media/backend
source venv/bin/activate
pip install -r requirements.txt
```

Then run `uvicorn` again.

---

### 3. `Address already in use` (port 8000 or 5173)

**Cause:** Something is already using that port.

**Fix for port 8000:**

```bash
lsof -i :8000
kill -9 <PID>
```

Replace `<PID>` with the number in the second column. Or use a different port:

```bash
uvicorn main:app --reload --port 8001
```

If you change backend port, update `frontend/.env`:

```
VITE_API_BASE_URL=http://localhost:8001
```

Restart `npm run dev` after changing `.env`.

---

### 4. Frontend loads but shows errors / "Network Error"

**Cause:** Backend is not running, or wrong API URL.

**Fix:**

1. Make sure Terminal 1 shows `Application startup complete`
2. Open http://localhost:8000 — should show JSON like `{"status":"ok",...}`
3. Check `frontend/.env` contains:

```
VITE_API_BASE_URL=http://localhost:8000
```

4. Stop frontend (`Ctrl + C`) and run `npm run dev` again

---

### 5. CORS error in browser console

**Cause:** Frontend URL not allowed by backend.

**Fix:** Backend should allow localhost by default. Ensure you open http://localhost:5173 (not a different port).

---

### 6. NLTK / SSL warnings during model training

**Cause:** macOS certificate issue — common on Mac.

**Fix:** The app uses a built-in fallback. Training should still complete. If training fails, run:

```bash
cd ~/Programming/sentiment-analysis-social-media/backend
source venv/bin/activate
/Applications/Python\ 3.*/Install\ Certificates.command
```

(Adjust path to your Python install if needed.)

---

### 7. `permission denied` when running scripts

**Fix:**

```bash
chmod +x ~/Programming/sentiment-analysis-social-media/scripts/*.sh
```

---

## Using the Automated Script (Easier)

After Node.js is installed and one-time setup is done:

```bash
cd ~/Programming/sentiment-analysis-social-media
chmod +x scripts/*.sh
./scripts/setup.sh      # first time only
./scripts/start-dev.sh  # starts both servers
```

Press `Ctrl + C` to stop both servers.

---

## What to Show in Your Viva

1. http://localhost:5173 — Home page
2. Live Analysis — run a prediction
3. Dashboard — charts
4. http://localhost:8000/docs — API documentation

Full demo script: [VIVA_DEMO.md](VIVA_DEMO.md)

---

## Still Stuck?

Run this diagnostic and share the output with your guide/teacher:

```bash
echo "=== Python ===" && python3 --version
echo "=== Node ===" && node --version 2>&1
echo "=== npm ===" && npm --version 2>&1
echo "=== Project ===" && ls ~/Programming/sentiment-analysis-social-media
echo "=== Backend venv ===" && ls ~/Programming/sentiment-analysis-social-media/backend/venv 2>&1
echo "=== Model files ===" && ls ~/Programming/sentiment-analysis-social-media/backend/app/ml/models/ 2>&1
```
