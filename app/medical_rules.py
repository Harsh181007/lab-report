# app/medical_rules.py

def classify_hemoglobin(value):
    if value is None:
        return "UNKNOWN"

    if value < 7:
        return "CRITICAL LOW"
    elif value < 12:
        return "LOW"
    elif value <= 17:
        return "NORMAL"
    else:
        return "HIGH"


def classify_wbc(value):
    if value is None:
        return "UNKNOWN"

    if value < 4000:
        return "LOW"
    elif value <= 11000:
        return "NORMAL"
    else:
        return "HIGH"


def classify_platelets(value):
    if value is None:
        return "UNKNOWN"

    if value < 50000:
        return "CRITICAL LOW"
    elif value < 150000:
        return "LOW"
    elif value <= 450000:
        return "NORMAL"
    else:
        return "HIGH"


def classify_all(parameters):
    """
    parameters = {
        "hemoglobin": value,
        "wbc": value,
        "platelets": value
    }
    """

    return {
        "hemoglobin": classify_hemoglobin(parameters.get("hemoglobin")),
        "wbc": classify_wbc(parameters.get("wbc")),
        "platelets": classify_platelets(parameters.get("platelets"))
    }