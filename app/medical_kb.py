medical_ranges = {
    "hemoglobin": (12, 17.5),
    "wbc": (4000, 11000),
    "platelets": (150000, 450000),
    "rbc": (4.2, 6.1),

    "mcv": (80, 100),
    "mch": (27, 33),
    "mchc": (32, 36),
    "rdw": (11.5, 14),

    "neutrophils": (40, 70),
    "lymphocytes": (20, 40),
    "eosinophils": (1, 6),
    "monocytes": (2, 8),
    "basophils": (0, 1),

    "hematocrit": (38, 50),   # 🔥 important
    "pcv": (38, 50),          # alias

    "creatinine": (0.6, 1.3)
}

# 🔥 EXPANDED NORMALIZATION MAP (SCALABLE)
PARAMETER_MAP = {
    "hemoglobin": ["hb", "hgb", "haemoglobin", "hemoglobin level"],
    "wbc": ["wbc", "white blood cell", "total wbc count", "wbc count", "leukocytes"],
    "platelets": ["platelet", "platelet count", "platelets"],
    "rbc": ["rbc", "red blood cell"],
    "mcv": ["mcv"],
    "mch": ["mch"],
    "mchc": ["mchc"],

    "glucose": ["glucose", "blood sugar", "fasting glucose", "blood sugar fasting"],

    "cholesterol": ["cholesterol", "serum cholesterol", "total cholesterol"],
    "triglycerides": ["triglycerides"],
    "hdl": ["hdl"],
    "ldl": ["ldl"],

    "creatinine": ["creatinine", "serum creatinine"],
    "urea": ["urea", "blood urea"],

    "sodium": ["sodium"],
    "potassium": ["potassium"],

    "neutrophils": ["neutrophils"],
    "lymphocytes": ["lymphocytes"],
    "eosinophils": ["eosinophils"],
    "monocytes": ["monocytes"],
    "basophils": ["basophils"],

    "pcv": ["pcv", "packed cell volume"],
    "rdw": ["rdw"]
}


def normalize_param(name):
    name = name.lower().strip()

    for standard, variations in PARAMETER_MAP.items():
        for v in variations:
            if v in name:
                return standard

    return name  # fallback


# 🔥 UNIT NORMALIZATION (IMPORTANT)
def normalize_value(param, value, unit):
    if not unit:
        return value

    unit = unit.lower()

    # Platelets in lakh → convert to absolute
    if param == "platelets" and "lakh" in unit:
        return value * 100000

    # WBC in thousands (rare case)
    if param == "wbc" and value < 1000:
        return value * 1000

    return value


# 🔥 MAIN EVALUATION FUNCTION (FIXED)
def evaluate_parameters(params):
    evaluated = {}

    for item in params:
        raw_name = item.get("parameter", "")
        value = item.get("value", None)
        unit = item.get("unit", "")

        if value is None:
            continue

        name = normalize_param(raw_name)

        # Normalize value
        value = normalize_value(name, value, unit)

        if name in medical_ranges:
            low, high = medical_ranges[name]  # ✅ FIXED

            if value < low:
                status = "LOW"
            elif value > high:
                status = "HIGH"
            else:
                status = "NORMAL"
        else:
            status = "UNKNOWN"

        # Handle duplicate parameters (keep latest)
        evaluated[name] = {
            "value": value,
            "unit": unit,
            "status": status
        }

    return evaluated