from app.llm_extractor import call_gemini
import os

def generate_medical_summary(values):

    if os.getenv("APP_MODE") == "cheap":
        return {
            "summary": "Summary disabled (cheap mode)"
        }

    print("🚨 SUMMARY CALLED ONCE")

    prompt = f"""
You are a clinical lab assistant.

Given these lab values:
{values}

STRICT FORMAT:

Abnormal Parameters:
- parameter: value (LOW/HIGH)

Explanation:
- short explanation

Overall Interpretation:
- 2-3 lines

Possible Causes:
- list

Recommendation:
- what to do

IMPORTANT:
- DO NOT include Risk Level anywhere
"""

    response = call_gemini(prompt)

    if not response:
        return {
            "summary": "Summary unavailable"
        }

    return {
        "summary": response
    }