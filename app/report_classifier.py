def classify_report(values):

    cbc_params = {"hemoglobin", "wbc", "platelets", "rbc", "mcv"}
    lft_params = {"bilirubin", "sgpt", "sgot"}

    keys = set(values.keys())

    if len(keys & cbc_params) >= 2:
        return "CBC"

    if len(keys & lft_params) >= 2:
        return "LFT"

    return "GENERAL"