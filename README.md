# Lab Report AI

<div align="center">

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-frontend-ff4b4b.svg)
![SQLite](https://img.shields.io/badge/SQLite-database-003b57.svg)

*A FastAPI + Streamlit application for analyzing medical lab reports, tracking patient history, and comparing report trends.*

</div>

---

## Overview

**Lab Report AI** is a web-based medical report analysis system that helps users upload lab report PDFs, extract important medical values, calculate risk levels, generate summaries, and compare patient reports over time.

The project is built with a **FastAPI backend** and a **Streamlit frontend**. The backend handles authentication, report processing, database operations, and analysis logic. The frontend provides a simple dashboard where users can log in, upload reports, view patient records, compare report trends, and ask questions about saved report history.

> This project is for educational and assistive purposes only. It is not a replacement for professional medical advice, diagnosis, or treatment.

## ⚡ Quick Start

```bash
git clone https://github.com/Harsh181007/lab-report-ai.git
cd lab-report-ai
pip install -r requirements.txt
uvicorn app.main:app --reload
streamlit run frontend/frontend_app.py
```

---

## Features

### Authentication System

- User signup and login
- JWT-based authentication
- Password hashing with bcrypt
- Patient data linked to individual users

### PDF Report Upload

- Upload medical lab reports in PDF format
- Extract report text using OCR
- Detect patient name from report text
- Review detected patient details before analysis

### Medical Value Extraction

- Extract common medical parameters from lab report text
- Regex-based fallback extraction for stable parsing
- Normalized parameter names for consistent output
- Supports CBC-style reports and selected general values

### Risk Analysis

- Compares extracted values with predefined normal ranges
- Detects abnormal and severe values
- Returns risk level as `LOW`, `MEDIUM`, or `HIGH`
- Includes critical checks for hemoglobin, WBC, and platelet count

### Patient Dashboard

- Store reports by patient
- View all patients for the logged-in user
- Prevent duplicate report uploads
- Maintain timestamped report history

### Report Comparison

- Compare multiple reports for the same patient
- Show parameter-wise trend data
- Display report trends using Streamlit charts
- Track changes in lab values over time

### Ask AI

- Ask questions about a patient's saved report history
- Uses stored reports as context
- Returns simple, practical answers for easier understanding

---

## Tech Stack

- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Database**: SQLite
- **Authentication**: JWT, python-jose
- **Password Security**: Passlib, bcrypt
- **OCR**: Tesseract OCR, pdf2image
- **Data Handling**: Pandas, JSON
- **API Communication**: Requests

---

## Project Structure

```text
lab-report-ai/
|-- app/
|   |-- main.py                 # FastAPI routes and backend entry point
|   |-- parser.py               # PDF OCR and patient-name extraction
|   |-- extractor.py            # Main extraction pipeline
|   |-- fallback_extractor.py   # Regex-based medical value extraction
|   |-- llm_extractor.py        # AI helper functions
|   |-- summary_generator.py    # Report summary generation
|   |-- risk_engine.py          # Risk-level calculation
|   |-- report_classifier.py    # Report type classifier
|   |-- database.py             # SQLite database operations
|   `-- medical_rules.py        # Medical classification helpers
|-- data/
|   |-- auto_test_data.json
|   |-- history.json
|   |-- medical_data.json
|   `-- test_data.json
|-- frontend/
|   `-- frontend_app.py         # Streamlit frontend
|-- check_models.py             # Model checking utility
|-- evaluation.py               # Evaluation script
|-- medical.db                  # Local SQLite database
|-- requirements.txt            # Python dependencies
`-- README.md
```

---

## Installation

### Prerequisites

- Python 3.10 or higher
- Git
- Tesseract OCR
- Poppler

### Setup Instructions

1. **Clone the repository**

```bash
git clone https://github.com/Harsh181007/lab-report-ai.git
cd lab-report-ai
```

2. **Create and activate a virtual environment**

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Install external OCR tools**

- Install **Tesseract OCR**
- Install **Poppler**
- Add Poppler to your system path

On Windows, the project currently expects Tesseract at:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed in another location, update the path in `app/parser.py`.

---

## Configuration

Create a `.env` file in the project root:

```env
SECRET_KEY=replace_with_a_secure_secret_key
APP_MODE=cheap
```

### Environment Variables

| Variable | Description |
| --- | --- |
| `SECRET_KEY` | Secret key used for JWT token generation |
| `APP_MODE` | Use `cheap` for regex-only mode or `prod` if AI helper functions are configured |

For deployment, set these environment variables directly in your hosting platform instead of committing a `.env` file.

---

## Running Locally

### 1. Start the FastAPI Backend

```bash
uvicorn app.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

FastAPI documentation will be available at:

```text
http://127.0.0.1:8000/docs
```

### 2. Start the Streamlit Frontend

Open a second terminal and run:

```bash
streamlit run frontend/frontend_app.py
```

The frontend will open at:

```text
http://localhost:8501
```

---

## Deployment

This project has two parts that need to run separately:

1. **FastAPI backend**
2. **Streamlit frontend**

### Backend Start Command

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend Start Command

```bash
streamlit run frontend/frontend_app.py --server.port 8501 --server.address 0.0.0.0
```

### Important Deployment Note

The Streamlit frontend currently uses this backend URL:

```python
API_URL = "http://127.0.0.1:8000"
```

Before deployment, update `API_URL` in `frontend/frontend_app.py` to your deployed backend URL.

Example:

```python
API_URL = "https://your-backend-url.com"
```

---

## Application Flow

1. User creates an account or logs in.
2. User uploads a PDF medical report.
3. Backend extracts text from the report.
4. Medical values are extracted from the report text.
5. Patient details and values are reviewed.
6. Report is analyzed and saved.
7. User views summary and risk level.
8. User compares multiple reports for the same patient.
9. User asks questions about saved report history.

---

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/signup/` | Create a new user account |
| `POST` | `/login/` | Authenticate user and return JWT token |
| `POST` | `/detect-patient/` | Upload PDF and extract patient name plus values |
| `POST` | `/analyze/` | Analyze extracted values and save report |
| `GET` | `/patients/` | Fetch patients for logged-in user |
| `GET` | `/compare/` | Compare saved reports for a patient |
| `POST` | `/ask/` | Ask a question about patient report history |

---

## Supported Medical Parameters

The current extractor focuses mainly on CBC-style reports and selected general parameters:

- Hemoglobin
- RBC
- WBC
- Platelets
- Neutrophils
- Lymphocytes
- Eosinophils
- Monocytes
- Basophils
- MCV
- MCH
- MCHC
- RDW
- Hematocrit / PCV
- Creatinine

---

## Sample Output

```json
{
  "patient_name": "John Doe",
  "report_type": "CBC",
  "values": {
    "hemoglobin": 13.5,
    "wbc": 7200,
    "platelets": 250000,
    "rbc": 4.8,
    "mcv": 88
  },
  "risk_level": "LOW"
}
```

---

## Risk Rules

The risk engine checks values against normal ranges:

| Parameter | Normal Range |
| --- | --- |
| Hemoglobin | 12-17 |
| WBC | 4,000-11,000 |
| Platelets | 150,000-400,000 |
| RBC | 4.2-6.1 |
| MCV | 80-100 |
| MCH | 27-33 |
| MCHC | 30-36 |
| Hematocrit | 40-52 |

High risk may be triggered when:

- Hemoglobin is below 8
- Platelets are below 50,000
- WBC is above 20,000 or below 2,000

---

## Known Issues

- OCR accuracy depends on PDF quality and scan clarity.
- Poppler must be installed separately for PDF conversion.
- Tesseract path is currently hardcoded for Windows in `app/parser.py`.
- SQLite is suitable for local development, but a production database is recommended for deployment.
- The current extraction logic is strongest for CBC-style reports.
- Frontend backend URL must be changed before deployment.

---

## Future Enhancements

- Add support for LFT, KFT, lipid profile, thyroid profile, and glucose reports.
- Add downloadable PDF summaries.
- Add report image preview before analysis.
- Add admin and doctor roles.
- Move deployment configuration into environment variables.
- Add encrypted storage for sensitive medical data.
- Improve OCR preprocessing for low-quality scans.
- Add unit tests for extraction, risk scoring, and API routes.
- Add production database support.

---

## Contributing

Contributions are welcome. To contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test the application.
5. Open a pull request.

### Development Guidelines

- Follow clean Python coding practices.
- Keep medical rules easy to review and update.
- Avoid committing real patient data.
- Add tests when changing extraction or risk logic.
- Update documentation when features change.

---

## Acknowledgments

- Streamlit for the frontend framework
- FastAPI for backend API development
- Tesseract OCR for text extraction
- Python open-source libraries used throughout the project

---

## Medical Disclaimer

Lab Report AI is not a medical diagnosis system. It is designed to organize, summarize, and assist with understanding lab report data. Always consult a qualified healthcare professional before making any medical decision.
