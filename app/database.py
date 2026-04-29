import sqlite3
import json
import uuid

DB_NAME = "medical.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # ✅ USERS TABLE
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # ✅ PATIENTS LINKED TO USER
    c.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            user_id TEXT,
            name TEXT
        )
    """)

    # ✅ REPORTS
    c.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT,
            report_type TEXT,
            timestamp TEXT,
            report_data TEXT,
            file_hash TEXT
        )
    """)

    conn.commit()
    conn.close()

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password):
    return pwd_context.hash(password)


def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)


# =========================
# USER FUNCTIONS
# =========================
def create_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    user_id = str(uuid.uuid4())
    hashed = hash_password(password)

    c.execute(
        "INSERT INTO users (user_id, username, password) VALUES (?, ?, ?)",
        (user_id, username, hashed)
    )

    conn.commit()
    conn.close()
    return user_id


def get_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT user_id, password FROM users WHERE username=?",
        (username,)
    )

    row = c.fetchone()
    conn.close()

    if not row:
        return None

    user_id, hashed = row

    if verify_password(password, hashed):
        return user_id

    return None


# =========================
# PATIENT FUNCTIONS
# =========================
def create_patient(name, user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    patient_id = str(uuid.uuid4())

    c.execute(
        "INSERT INTO patients (patient_id, user_id, name) VALUES (?, ?, ?)",
        (patient_id, user_id, name)
    )

    conn.commit()
    conn.close()
    return patient_id


def get_patient_by_name(name, user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT patient_id FROM patients WHERE LOWER(name)=LOWER(?) AND user_id=?",
        (name, user_id)
    )

    row = c.fetchone()
    conn.close()

    return row[0] if row else None


def get_all_patients(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT patient_id, name FROM patients WHERE user_id=?",
        (user_id,)
    )

    rows = c.fetchall()
    conn.close()

    return [{"patient_id": r[0], "name": r[1]} for r in rows]


# =========================
# REPORT FUNCTIONS
# =========================
def insert_report(patient_id, report_type, timestamp, values, file_hash):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "INSERT INTO reports (patient_id, report_type, timestamp, report_data, file_hash) VALUES (?, ?, ?, ?, ?)",
        (patient_id, report_type, timestamp, json.dumps(values), file_hash)
    )

    conn.commit()
    conn.close()


def report_exists(patient_id, file_hash):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT id FROM reports WHERE patient_id=? AND file_hash=?",
        (patient_id, file_hash)
    )

    exists = c.fetchone() is not None
    conn.close()

    return exists


def get_reports(patient_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT timestamp, report_data FROM reports WHERE patient_id=?",
        (patient_id,)
    )

    rows = c.fetchall()
    conn.close()

    return [
        {"timestamp": r[0], "values": json.loads(r[1])}
        for r in rows
    ]