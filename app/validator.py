VALID_PARAMETERS = {
    "hemoglobin", "wbc", "platelets", "rbc",
    "mcv", "mch", "mchc",
    "neutrophils", "lymphocytes",
    "bilirubin", "cholesterol",
    "creatinine", "urea"
}


def clean_parameters(values):
    cleaned = {}

    for k, v in values.items():
        key = k.lower().strip()

        if key in VALID_PARAMETERS:
            try:
                cleaned[key] = float(v)
            except:
                continue

    return cleaned