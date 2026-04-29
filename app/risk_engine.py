# -------------------------
# NORMAL RANGES (extendable)
# -------------------------
NORMAL_RANGES = {
    "hemoglobin": (12, 17),
    "wbc": (4000, 11000),
    "platelets": (150000, 400000),
    "rbc": (4.2, 6.1),
    "mcv": (80, 100),
    "mch": (27, 33),
    "mchc": (30, 36),
    "hematocrit": (40, 52),
}


# -------------------------
# CLASSIFY PARAMETER
# -------------------------
def classify_param(param, value):

    if param in NORMAL_RANGES:
        low, high = NORMAL_RANGES[param]

        if value < low:
            return "LOW"
        elif value > high:
            return "HIGH"
        else:
            return "NORMAL"

    # 🔥 UNKNOWN PARAM → treat as NORMAL (safe default)
    return "NORMAL"


# -------------------------
# CALCULATE RISK
# -------------------------
def calculate_risk(values):

    abnormal_count = 0
    severe_flag = False

    for param, value in values.items():

        try:
            value = float(value)
        except:
            continue

        status = classify_param(param, value)

        if status != "NORMAL":
            abnormal_count += 1

        # -------------------------
        # CRITICAL CONDITIONS
        # -------------------------
        if param == "hemoglobin" and value < 8:
            severe_flag = True

        if param == "platelets" and value < 50000:
            severe_flag = True

        if param == "wbc" and (value > 20000 or value < 2000):
            severe_flag = True

    # -------------------------
    # FINAL DECISION
    # -------------------------
    if severe_flag:
        return "HIGH"

    if abnormal_count >= 4:
        return "MEDIUM"

    return "LOW"