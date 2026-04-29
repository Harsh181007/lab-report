import streamlit as st
import requests
import pandas as pd
import json
import re

API_URL = "https://lab-report-ai-backend.onrender.com"

st.set_page_config(layout="wide")
st.title("🧠 Medical Report Analyzer")


def safe_json(res):
    try:
        return res.json()
    except:
        st.error("Backend error")
        st.text(res.text)
        st.stop()


# =========================
# SAFE DATAFRAME
# =========================
def safe_dataframe(values_dict):
    cleaned = []

    for k, v in values_dict.items():
        try:
            value = float(v)
        except:
            continue

        cleaned.append({
            "Parameter": k.replace("_", " ").upper(),
            "Value": value
        })

    return pd.DataFrame(cleaned)


# =========================
# AUTH SYSTEM
# =========================
st.sidebar.header("Account")

if "token" in st.session_state:

    st.sidebar.success("✅ Logged in")

    if st.sidebar.button("Logout"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

else:
    mode = st.sidebar.radio("Select", ["Login", "Sign Up"])

    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")

    if mode == "Sign Up":
        if st.sidebar.button("Create Account"):
            res = requests.post(
                f"{API_URL}/signup/",
                data={"username": username, "password": password}
            )
            data = safe_json(res)

            if "error" in data:
                st.sidebar.error(data["error"])
            else:
                st.sidebar.success("Account created! Please login.")

    elif mode == "Login":
        if st.sidebar.button("Login"):

            if not username or not password:
                st.sidebar.error("Enter credentials")
                st.stop()

            res = requests.post(
                f"{API_URL}/login/",
                data={"username": username, "password": password}
            )

            data = safe_json(res)

            if "access_token" in data:
                st.session_state["token"] = data["access_token"]
                st.sidebar.success("Logged in successfully")
                st.rerun()
            else:
                st.sidebar.error("Invalid credentials")


# =========================
# BLOCK ACCESS
# =========================
if "token" not in st.session_state:
    st.warning("Please login first")
    st.stop()


# =========================
# DASHBOARD
# =========================
st.header("👤 Patient Dashboard")

res = requests.get(
    f"{API_URL}/patients/",
    params={"token": st.session_state["token"]}
)

patients = safe_json(res)

if isinstance(patients, dict) and "error" in patients:
    st.error(patients["error"])
    st.stop()

if not isinstance(patients, list):
    st.error("Invalid data received")
    st.text(patients)
    st.stop()

if patients:
    options = {}

    for p in patients:
        if isinstance(p, dict) and "name" in p and "patient_id" in p:
            options[f"{p['name']} ({p['patient_id'][:6]})"] = p

    selected = st.selectbox(
        "Select Patient",
        ["-- Select Patient --"] + list(options.keys())
    )

    if selected != "-- Select Patient --":
        st.session_state["pid"] = options[selected]["patient_id"]

else:
    st.info("No patients available yet")


# =========================
# 📈 COMPARE
# =========================
if "pid" in st.session_state:

    st.subheader("📈 Compare Reports")

    if st.button("Load Comparison"):
        res = requests.get(
            f"{API_URL}/compare/",
            params={
                "token": st.session_state["token"],
                "patient_id": st.session_state["pid"]
            }
        )

        data = safe_json(res)

        if "error" in data:
            st.warning(data["error"])
        else:
            comparison = data.get("comparison", {})

            if comparison:
                selected_param = st.selectbox(
                    "Select Parameter",
                    list(comparison.keys())
                )

                records = comparison[selected_param]
                df = pd.DataFrame(records)

                if not df.empty:
                    df = df.sort_values("timestamp")
                    st.area_chart(df.set_index("timestamp")["value"])
            else:
                st.warning("No comparison data available")


# =========================
# 🤖 ASK AI
# =========================
if "pid" in st.session_state:

    st.subheader("🤖 Ask AI")

    q = st.text_input("Ask question")

    if st.button("Ask"):
        res = requests.post(
            f"{API_URL}/ask/",
            params={
                "token": st.session_state["token"],
                "patient_id": st.session_state["pid"],
                "question": q
            }
        )

        data = safe_json(res)
        st.success(data.get("answer", ""))


# =========================
# UPLOAD
# =========================
st.header("📄 Upload Report")

file = st.file_uploader("Upload PDF", type=["pdf"])

if file:

    if "values" not in st.session_state:

        res = requests.post(
            f"{API_URL}/detect-patient/",
            files={"file": file}
        )

        data = safe_json(res)

        values = data.get("values", {})
        lab_params = data.get("lab_parameters", [])

        values.pop("lab_parameters", None)

        for item in lab_params:
            name = item.get("parameter", "").lower()
            value = item.get("result")

            if not name or value is None:
                continue

            try:
                value = float(value)
            except:
                continue

            name = re.sub(r'(\b[a-z])\.\s*', r'\1', name)
            name = name.replace(" ", "_")
            name = re.sub(r'[^a-z0-9_]', '', name)

            values[name] = value

        st.session_state["values"] = values
        st.session_state["name"] = data.get("detected_name", "")

    name = st.text_input("Patient Name", st.session_state["name"])

    if st.button("Analyze"):

        res = requests.post(
            f"{API_URL}/analyze/",
            data={
                "token": st.session_state["token"],
                "patient_id": "NEW",
                "patient_name": name,
                "values": json.dumps(st.session_state["values"])
            }
        )

        data = safe_json(res)

        if "error" in data:
            st.error(data["error"])
            st.stop()

        st.session_state["result"] = data


# =========================
# DISPLAY
# =========================
if "result" in st.session_state:

    d = st.session_state["result"]

    st.subheader(f"Patient: {d['patient_name']}")

    df = safe_dataframe(d["values"])

    st.markdown("### 📊 Extracted Parameters")

    st.dataframe(df, use_container_width=True)

    # =========================
    # AI INSIGHTS
    # =========================
    st.markdown("### 🧠 AI Medical Insights")

    risk = d["risk_level"]
    summary = d["summary"]

    if risk.lower() == "low":
        color = "#16a34a"
    elif risk.lower() == "medium":
        color = "#f59e0b"
    else:
        color = "#dc2626"

    st.markdown(f"""
    <div style="
        background-color: #111;
        padding: 20px;
        border-radius: 12px;
        border-left: 6px solid {color};
        margin-bottom: 15px;
    ">
        <h3 style="color:{color}; margin:0;">Risk Level: {risk.upper()}</h3>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="
        background-color: #111;
        padding: 20px;
        border-radius: 12px;
    ">
        <h4>🧾 Summary</h4>
        <p style="line-height:1.6;">{summary}</p>
    </div>
    """, unsafe_allow_html=True)