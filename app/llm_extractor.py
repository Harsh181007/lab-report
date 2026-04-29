import os
import json
import re
import time
import google.generativeai as genai

# -------------------------
# CONFIG
# -------------------------
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


# -------------------------
# 🔥 MODEL LIST (VALID NAMES)
# -------------------------
MODELS = [
    "models/gemini-2.5-flash",
    "models/gemini-2.5-pro"
]

# -------------------------
# 🔥 RETRY + FALLBACK LOGIC
# -------------------------
def call_gemini(prompt):

    print("\n🚀 CALLING GEMINI API...")
    print("MODE:", os.getenv("APP_MODE", "prod"))
    print("PROMPT LENGTH:", len(prompt))

    for model_name in MODELS:
        for attempt in range(3):
            try:
                print(f"👉 Trying {model_name} (attempt {attempt+1})")

                model = genai.GenerativeModel(model_name)

                response = model.generate_content(prompt)
                    
                if response and response.text:
                    print("✅ SUCCESS:", model_name)
                    return response.text.strip()

            except Exception as e:
                print(f"❌ FAILED {model_name}:", str(e))
                time.sleep(2)

    print("❌ ALL MODELS FAILED")
    return "AI could not generate a response. Please try again."


# -------------------------
# FLATTENER
# -------------------------
def flatten_medical_json(data):

    flat = {}

    try:
        cbc = data["medical_parameters"]["complete_blood_count"]

        for item in cbc.get("blood_counts", []):
            name = item["test_name"].lower().strip()
            val = item["result"]

            key_map = {
                "haemoglobin": "hemoglobin",
                "total r.b.c.": "rbc",
                "total w. b. c.": "wbc",
                "platelet count": "platelets"
            }

            key = key_map.get(name, name.replace(" ", "_"))

            try:
                flat[key] = float(val)
            except:
                continue

        for item in cbc.get("differential_count", []):
            key = item["test_name"].lower().strip()

            try:
                flat[key] = float(item["result"])
            except:
                continue

        for item in cbc.get("blood_indices", []):
            key = (
                item["test_name"]
                .lower()
                .replace(".", "")
                .replace(" ", "_")
            )

            try:
                flat[key] = float(item["result"])
            except:
                continue

    except Exception as e:
        print("FLATTEN ERROR:", e)

    return flat


# -------------------------
# EXTRACTION
# -------------------------
def extract_with_llm(text):

    if os.getenv("APP_MODE", "prod") == "cheap":
        print("⚠️ Skipping LLM (cheap mode)")
        return {}

    prompt = f"""
Extract ALL medical lab parameters from this report.

Return ONLY valid JSON.

STRICT RULES:
- No explanation
- No markdown
- No extra text
- Use lowercase keys
- Replace spaces with underscores
- Convert values to numbers
- If missing → null

Example:
{{
  "hemoglobin": 13.5,
  "wbc": 7000,
  "mcv": 82.1,
  "mch": 27.5
}}

Report:
{text[:3000]}
"""

    output = call_gemini(prompt)

    if not output:
        return {}

    # Extract JSON safely
    match = re.search(r"\{.*\}", output, re.DOTALL)

    if not match:
        print("❌ No JSON found in LLM output")
        return {}

    try:
        parsed = json.loads(match.group())

        if "medical_parameters" in parsed:
            return flatten_medical_json(parsed)
        else:
            return parsed

    except Exception as e:
        print("❌ JSON PARSE ERROR:", e)
        return {}