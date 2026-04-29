import re
import pdfplumber

DEBUG = True


# -------------------------
# PDF → TEXT + TABLE DATA
# -------------------------
def extract_text_and_tables(file):

    print("\n===== TEXT + TABLE EXTRACTION START =====")

    text = ""
    lab_parameters = []

    try:
        with pdfplumber.open(file) as pdf:

            print("Total pages:", len(pdf.pages))

            for i, page in enumerate(pdf.pages):

                page_text = page.extract_text() or ""
                text += "\n" + page_text

                print(f"\n--- PAGE {i+1} ---")
                print("Text length:", len(page_text))

                tables = page.extract_tables()
                print("Tables found:", len(tables))

                for table in tables:
                    for row in table:
                        if not row or len(row) < 2:
                            continue

                        try:
                            param = str(row[0]).strip()
                            result = str(row[1]).strip()

                            if param and result:
                                lab_parameters.append({
                                    "parameter": param,
                                    "result": result
                                })
                        except:
                            continue

    except Exception as e:
        print("❌ PDF ERROR:", str(e))
        return "", []

    print("\n===== TABLE RESULT =====")
    print("Lab params count:", len(lab_parameters))

    # 🔥 FALLBACK IF TABLE FAILS
    if len(lab_parameters) < 5:
        print("⚠️ Using text-based fallback")

        lines = text.split("\n")

        for line in lines:
            match = re.search(
                r"([a-zA-Z\.\s\(\)]+)\s*[:\-]\s*([\d\.]+)",
                line
            )

            if match:
                lab_parameters.append({
                    "parameter": match.group(1),
                    "result": match.group(2)
                })

    print("Final lab params:", len(lab_parameters))

    return text, lab_parameters
# -------------------------
# CLEAN TEXT
# -------------------------
def clean_text(text):

    text = text.lower()
    text = text.replace("haemogiobin", "haemoglobin")
    text = text.replace("w.b.c", "wbc")
    text = text.replace("r.b.c", "rbc")

    return text


# -------------------------
# NAME EXTRACTION
# -------------------------
def extract_patient_name(text):

    lines = text.split("\n")

    for line in lines:
        if "name" in line.lower():
            name = re.sub(r".*name\s*[:\-]*", "", line, flags=re.I)
            name = re.sub(r"[^a-zA-Z\s\.]", "", name)
            name = " ".join(name.split())

            if len(name.split()) >= 2:
                return name

    for line in lines[:10]:
        clean = re.sub(r"[^A-Z\s]", "", line)
        words = clean.split()

        if 2 <= len(words) <= 4:
            return " ".join(words)

    return "Unknown"


# -------------------------
# MAIN PIPELINE
# -------------------------
def process_report(file):

    from app.extractor import extract_parameters

    text, lab_parameters = extract_text_and_tables(file)
    text = clean_text(text)

    if DEBUG:
        print("\n===== DEBUG: CLEAN TEXT SAMPLE =====")
        print(text[:500])

    raw_data = {
        "lab_parameters": lab_parameters
    }

    values = extract_parameters(text, raw_data={"lab_parameters": lab_parameters})

    patient_name = extract_patient_name(text)

    return {
        "patient_name": patient_name,
        "values": values,
        "lab_parameters": lab_parameters
    }