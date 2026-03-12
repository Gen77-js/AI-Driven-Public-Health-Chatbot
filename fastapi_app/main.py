from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import shutil, os, json, uuid
from typing import Optional
from pydantic import BaseModel
import subprocess
import soundfile as sf
import pyttsx3

BASE_DIR = os.path.dirname(__file__)
TRUSTED_KB_PATH = os.path.join(BASE_DIR, "trusted_kb.json")
QUERIES_PATH = os.path.join(BASE_DIR, "queries.json")

app = FastAPI(title="Public Health Assistant (Prototype)")

with open(TRUSTED_KB_PATH, "r", encoding="utf-8") as f:
    TRUSTED_KB = json.load(f)

# Load existing queries or create empty list
if os.path.exists(QUERIES_PATH):
    with open(QUERIES_PATH, "r", encoding="utf-8") as f:
        try:
            SAVED_QUERIES = json.load(f)
        except:
            SAVED_QUERIES = []
else:
    SAVED_QUERIES = []


# ========== Simple endpoints ==========

@app.get("/health")
def health():
    return {"status": "ok", "service": "public-health-assistant-prototype"}


class QueryIn(BaseModel):
    text: str
    user_id: Optional[str] = None
    lang: Optional[str] = None
    location: Optional[str] = None
    source: Optional[str] = None   # ✅ added for logging
    answer: Optional[str] = None   # ✅ added so q.answer won't break


@app.post("/query")
async def query_bot(q: QueryIn):
    """
    Receives user text, detects language (if not provided), checks trusted KB,
    returns an answer, and logs query-response into queries.json
    """
    from langdetect import detect

    text = q.text or ""
    lang = q.lang
    if not lang:
        try:
            lang = detect(text)
        except:
            lang = "en"

    lang_key = "en"
    if lang.startswith("hi"):
        lang_key = "hi"
    elif lang.startswith("or"):
        lang_key = "or"

    # Find KB match
    answer = None
    for k, v in TRUSTED_KB.get(lang_key, {}).items():
        if k.lower() in text.lower():
            answer = v
            break

    if not answer:
        if q.answer:  # ✅ now works because we added it in QueryIn
            answer = q.answer
        else:
            if lang_key == "hi":
                answer = "मुझे सही जानकारी सत्यापित स्रोतों में नहीं मिली। कृपया नज़दीकी क्लिनिक से संपर्क करें।"
            elif lang_key == "or":
                answer = "ମୋତେ ନିଶ୍ଚିତ ଉତ୍ତର ମିଳିଲା ନାହିଁ। ଦୟାକରି ନିକଟର ହସ୍ପିଟାଲକୁ ସମ୍ପର୍କ କରନ୍ତୁ।"
            else:
                answer = "No verified answer found. Please contact your local clinic."

    # ==== Save query & response ====
    log_entry = {
        "id": str(uuid.uuid4()),
        "user_id": q.user_id or "anonymous",
        "lang": lang_key,
        "query": text,
        "response": answer,
        "source": q.source or ("kb" if answer in TRUSTED_KB.get(lang_key, {}).values() else "llm"),  # ✅ safe now
        "location": q.location or ""
    }
    SAVED_QUERIES.append(log_entry)
    with open(QUERIES_PATH, "w", encoding="utf-8") as f:
        json.dump(SAVED_QUERIES, f, ensure_ascii=False, indent=2)

    return {"text": answer, "lang": lang_key, "source": log_entry["source"]}


@app.get("/queries")
def get_queries():
    """Return all stored user queries"""
    return SAVED_QUERIES


# ========== Voice endpoints (STT and TTS) ==========

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/stt")
async def stt(file: UploadFile = File(...)):
    """
    Accept WAV audio file, return recognized text using Vosk (offline).
    """
    from vosk import Model, KaldiRecognizer
    import wave

    content = await file.read()
    uid = str(uuid.uuid4())
    path = os.path.join(UPLOAD_DIR, f"{uid}_{file.filename}")
    with open(path, "wb") as f:
        f.write(content)

    wf = wave.open(path, "rb")
    model_path = os.path.join(BASE_DIR, "vosk-model-small")
    if not os.path.exists(model_path):
        return JSONResponse(status_code=400, content={"error": "Vosk model not found. Place model in fastapi_app/vosk-model-small"})
    model = Model(model_path)
    rec = KaldiRecognizer(model, wf.getframerate())
    results = []
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            results.append(json.loads(rec.Result()))
    results.append(json.loads(rec.FinalResult()))
    texts = [r.get("text", "") for r in results if r.get("text")]
    text = " ".join(texts).strip()
    return {"text": text}


@app.post("/tts")
async def tts(text: str = Form(...), lang: Optional[str] = Form("en")):
    """
    Generate TTS audio (wav) using pyttsx3 (offline). Returns path to file.
    """
    uid = str(uuid.uuid4())
    out_path = os.path.join(UPLOAD_DIR, f"{uid}.mp3")
    engine = pyttsx3.init()
    engine.save_to_file(text, out_path)
    engine.runAndWait()
    return {"audio_file": out_path}


# ========== Geo-targeted dummy alerts ==========

@app.post("/register_location")
def register_location(user_id: str = Form(...), lat: float = Form(...), lon: float = Form(...)):
    reg = {"user_id": user_id, "lat": lat, "lon": lon}
    fp = os.path.join(BASE_DIR, "registrations.json")
    regs = []
    if os.path.exists(fp):
        with open(fp, "r", encoding="utf-8") as f:
            regs = json.load(f)
    regs.append(reg)
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(regs, f, ensure_ascii=False, indent=2)
    return {"status": "registered", "user_id": user_id}


@app.post("/trigger_outbreak_alert")
def trigger_outbreak_alert(lat: float = Form(...), lon: float = Form(...), disease: str = Form(...)):
    fp = os.path.join(BASE_DIR, "registrations.json")
    if not os.path.exists(fp):
        return {"notified": []}
    with open(fp, "r", encoding="utf-8") as f:
        regs = json.load(f)
    notified = [r["user_id"] for r in regs]
    return {"notified": notified, "disease": disease, "message": f"Verified alert for {disease} in your area. Please follow prevention measures."}


@app.get("/trusted_kb")
def kb():
    return TRUSTED_KB
