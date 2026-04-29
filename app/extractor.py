import os
import re
from app.llm_extractor import extract_with_llm
from app.fallback_extractor import extract_with_regex

DEBUG = True


# -------------------------
# TEXT PREPROCESS
# -------------------------
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'(\b[a-z])\.\s*', r'\1', text)
    text = text.replace("haemoglobin", "hemoglobin")
    text = text.replace("total wbc", "wbc")
    text = text.replace("total rbc", "rbc")
    text = text.replace("platelet count", "platelets")
    text = re.sub(r"\s+", " ", text)
    return text


# -------------------------
# NORMALIZE KEYS
# -------------------------
def normalize_keys(data):
    out = {}
    for k, v in data.items():
        key = k.lower().replace(" ", "_").replace(".", "")
        out[key] = v
    return out


# -------------------------
# 🔥 DYNAMIC LAB PARSER
# -------------------------
def extract_from_lab_parameters(lab_params):

    results = {}

    if DEBUG:
        print("\n===== DEBUG: LAB PARAM NORMALIZATION =====")

    for item in lab_params:
        raw_name = item.get("parameter", "")
        value = item.get("result")

        if DEBUG:
            print("\nRAW:", raw_name, "| VALUE:", value)

        try:
            value = float(value)
        except:
            if DEBUG:
                print("❌ VALUE SKIPPED")
            continue

        name = raw_name.lower()
        name = re.sub(r'(\b[a-z])\.\s*', r'\1', name)
        name = name.replace(" ", "_")
        name = re.sub(r'[^a-z0-9_]', '', name)
        name = re.sub(r'_+', '_', name).strip("_")

        if DEBUG:
            print("NORMALIZED:", name)

        results[name] = value

    if DEBUG:
        print("\nLAB PARSED RESULT:", results)

    return results


# -------------------------
# SAFE MERGE
# -------------------------
def safe_merge(primary, secondary):
    final = primary.copy()

    for k, v in secondary.items():
        if v is None:
            continue
        if k not in final or final[k] is None:
            final[k] = v

    return final


# -------------------------
# MAIN
# -------------------------
def extract_parameters(text, raw_data=None):

    print("\n===== STEP 1: PREPROCESS =====")
    text = preprocess_text(text)

    if DEBUG:
        print("TEXT SAMPLE:", text[:300])

    # LAB PARAMETERS
    lab_data = {}
    if raw_data and "lab_parameters" in raw_data:
        print("\n===== STEP 2: LAB PARAMETERS =====")
        lab_data = extract_from_lab_parameters(raw_data["lab_parameters"])
        lab_data = normalize_keys(lab_data)

    # FALLBACK
    print("\n===== STEP 3: FALLBACK =====")
    fallback_data = extract_with_regex(text)
    fallback_data = normalize_keys(fallback_data)

    if DEBUG:
        print("FALLBACK:", fallback_data)

    # LLM
    print("\n===== STEP 4: LLM =====")
    llm_data = extract_with_llm(text)
    llm_data = normalize_keys(llm_data) if llm_data else {}

    if DEBUG:
        print("LLM:", llm_data)

    # MERGE
    print("\n===== STEP 5: MERGE =====")

    final = safe_merge(lab_data, fallback_data)
    final = safe_merge(final, llm_data)

    if DEBUG:
        print("\n===== FINAL OUTPUT =====")
        print("TOTAL KEYS:", len(final))
        for k, v in final.items():
            print(k, ":", v)

    # -------------------------
    # FILTER NON-MEDICAL KEYS
    # -------------------------

    VALID_KEYWORDS = [
        "hemoglobin", "haemoglobin",
        "rbc", "wbc", "platelet",
        "neutrophil", "lymphocyte",
        "eosinophil", "monocyte", "basophil",
        "mcv", "mch", "mchc", "rdw", "pcv"
    ]

    cleaned = {}

    for k, v in final.items():   # ✅ FIXED HERE
        key = k.lower()

        if any(word in key for word in VALID_KEYWORDS):
            cleaned[k] = v
        else:
            print(f"🚫 REMOVED NON-MEDICAL: {k}")

    return cleaned   # ✅ RETURN CLEANED DATA