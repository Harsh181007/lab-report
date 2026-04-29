import json
import requests

API_URL = "http://127.0.0.1:8000/analyze-text/"


def run_tests():
    with open("data/auto_test_data.json") as f:
        tests = json.load(f)

    total = len(tests)
    passed = 0

    for test in tests:
        print(f"\n🧪 Running: {test['name']}")

        try:
            response = requests.post(API_URL, json={"text": test["text"]})
            result = response.json()
        except Exception as e:
            print("❌ Request Failed:", e)
            continue

        values = result.get("values", {})

        print("📊 Extracted:", values)

        extracted_keys = list(values.keys())

        test_pass = True

        for expected in test["expected_present"]:
            found = any(expected in key for key in extracted_keys)

            if not found:
                print(f"❌ Missing: {expected}")
                test_pass = False
            else:
                print(f"✅ Found: {expected}")

        if test_pass:
            passed += 1

    print("\n========================")
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    print("========================")


if __name__ == "__main__":
    run_tests()