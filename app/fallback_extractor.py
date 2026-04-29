import re

DEBUG = True


PATTERNS = {
    "hemoglobin": r"(hemoglobin|haemoglobin)\s*[:\-]?\s*(\d+\.?\d*)",
    "rbc": r"(rbc)\s*[:\-]?\s*(\d+\.?\d*)",
    "wbc": r"(wbc)\s*[:\-]?\s*(\d+)",
    "platelets": r"(platelet[s]?)\s*[:\-]?\s*(\d+)",
}


def normalize(text):
    text = text.lower()
    text = re.sub(r'(\b[a-z])\.\s*', r'\1', text)
    text = text.replace(",", "")
    return text


def extract_with_regex(text):

    print("\n===== FALLBACK DEBUG =====")

    text = normalize(text)
    results = {}

    for param, pattern in PATTERNS.items():

        match = re.search(pattern, text)

        if match:
            try:
                value = float(match.group(2))
                results[param] = value

                if DEBUG:
                    print(f"Matched {param} → {value}")

            except:
                continue

    if DEBUG:
        print("FINAL FALLBACK:", results)

    return results