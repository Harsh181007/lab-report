import os
from app.summary_generator import call_gemini

def generate_clinical_insights(values, status):

    insights = []
    risk_score = 0

    # -------------------------
    # GENERIC RULE ENGINE
    # -------------------------
    for param, stat in status.items():

        name = param.replace("_", " ").title()

        if stat == "LOW":
            insights.append(f"{name} is below normal range")
            risk_score += 1

        elif stat == "HIGH":
            insights.append(f"{name} is above normal range")
            risk_score += 1

    if not insights:
        insights.append("All parameters are within normal range")

    # -------------------------
    # RISK LEVEL
    # -------------------------
    if risk_score >= 5:
        risk = "High"
    elif risk_score >= 2:
        risk = "Medium"
    else:
        risk = "Low"

    # -------------------------
    # OPTIONAL LLM LAYER (PROD ONLY)
    # -------------------------
    if os.getenv("APP_MODE") == "prod":
        try:
            prompt = f"""
You are a medical assistant.

Lab values:
{values}

Status:
{status}

Generate:
- short clinical insights
- possible conditions
- risk level

Be safe. Do not diagnose.
"""

            llm_output = call_gemini(prompt)

            return {
                "insights": insights,
                "risk_level": risk,
                "llm_insights": llm_output
            }

        except:
            pass

    return {
        "insights": insights,
        "risk_level": risk
    }