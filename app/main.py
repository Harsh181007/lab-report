import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from jose import JWTError, jwt
import json
import hashlib

from app.parser import process_report
from app.summary_generator import generate_medical_summary
from app.database import (
    init_db,
    insert_report,
    get_reports,
    create_patient,
    get_all_patients,
    report_exists,
    get_user,
    get_patient_by_name,
    create_user
)
from app.report_classifier import classify_report
from app.risk_engine import calculate_risk
from app.llm_extractor import call_gemini

# =========================
# ENV + JWT CONFIG
# =========================
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

init_db()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("user_id")
    except JWTError:
        return None


def clean_patient_name(name):
    return " ".join([w.capitalize() for w in name.strip().split()])


# =========================
# AUTH
# =========================
@app.post("/signup/")
def signup(username: str = Form(...), password: str = Form(...)):
    try:
        user_id = create_user(username, password)
        return {"message": "User created", "user_id": user_id}
    except:
        return {"error": "User already exists"}


@app.post("/login/")
def login(username: str = Form(...), password: str = Form(...)):
    user_id = get_user(username, password)

    if not user_id:
        return {"error": "Invalid credentials"}

    token = create_access_token({"user_id": user_id})
    return {"access_token": token}


# =========================
# DETECT
# =========================

import tempfile

@app.post("/detect-patient/")
async def detect_patient(file: UploadFile = File(...)):

    print("\n===== DETECT PATIENT START =====")

    try:
        contents = await file.read()

        print("File received:", file.filename)
        print("File size:", len(contents))

        # 🔥 Save to temp file (IMPORTANT FOR RENDER)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp:
            temp.write(contents)
            temp_path = temp.name

        print("Temp file path:", temp_path)

        # Process using file path
        result = process_report(temp_path)

        print("\n===== DEBUG =====")
        print("Patient:", result.get("patient_name"))
        print("Lab Params Count:", len(result.get("lab_parameters", [])))
        print("Values Count:", len(result.get("values", {})))

        # cleanup
        os.remove(temp_path)

        return {
            "detected_name": result.get("patient_name", "Unknown"),
            "values": result.get("values", {}),
            "lab_parameters": result.get("lab_parameters", [])
        }

    except Exception as e:
        print("❌ ERROR:", str(e))
        return {"error": str(e)}

# =========================
# ANALYZE
# =========================
@app.post("/analyze/")
async def analyze_report(
    token: str = Form(...),
    patient_id: str = Form(...),
    patient_name: str = Form(...),
    values: str = Form(...)
):
    try:
        user_id = verify_token(token)

        if not user_id:
            return {"error": "Unauthorized"}

        values = json.loads(values)

        if not values:
            return {"error": "No extracted values"}

        patient_name = clean_patient_name(patient_name)

        existing = get_patient_by_name(patient_name, user_id)

        if existing:
            patient_id = existing
        else:
            patient_id = create_patient(patient_name, user_id)

        file_hash = hashlib.md5(
            json.dumps(values, sort_keys=True).encode()
        ).hexdigest()

        if report_exists(patient_id, file_hash):
            return {"error": "This report is already uploaded"}

        summary_data = generate_medical_summary(values)
        risk = calculate_risk(values)

        timestamp = datetime.now().isoformat()
        report_type = classify_report(values)

        insert_report(patient_id, report_type, timestamp, values, file_hash)

        return {
            "patient_id": patient_id,
            "patient_name": patient_name,
            "timestamp": timestamp,
            "report_type": report_type,
            "values": values,
            "summary": summary_data.get("summary"),
            "risk_level": risk
        }

    except Exception as e:
        return {"error": str(e)}


# =========================
# PATIENTS
# =========================
@app.get("/patients/")
def get_patients(token: str):
    user_id = verify_token(token)

    if not user_id:
        return {"error": "Unauthorized"}

    return get_all_patients(user_id)


# =========================
# COMPARE
# =========================
@app.get("/compare/")
def compare_reports(token: str, patient_id: str):
    user_id = verify_token(token)

    if not user_id:
        return {"error": "Unauthorized"}

    reports = get_reports(patient_id)

    if len(reports) < 2:
        return {"error": "Not enough reports"}

    comparison = {}

    for r in reports:
        for k, v in r["values"].items():
            try:
                v = float(v)
            except:
                continue

            comparison.setdefault(k, []).append({
                "timestamp": r["timestamp"],
                "value": v
            })

    return {"comparison": comparison}


# =========================
# ASK AI
# =========================
@app.post("/ask/")
def ask_question(token: str, patient_id: str, question: str):
    user_id = verify_token(token)

    if not user_id:
        return {"error": "Unauthorized"}

    reports = get_reports(patient_id)

    if not reports:
        return {"answer": "No reports found"}

    context = ""
    for r in reports:
        context += f"\nReport ({r['timestamp']}): {r['values']}\n"

    prompt = f"""
You are a medical assistant.

Here are patient reports:
{context}

Answer clearly using medical reasoning.
Do NOT give vague answers.
Be specific and helpful.

Question:
{question}
"""

    answer = call_gemini(prompt)

    return {"answer": answer}