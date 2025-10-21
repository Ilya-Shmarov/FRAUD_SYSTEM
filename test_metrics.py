import requests

def test_metrics():
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Metrics endpoint works!")
            print("First 10 lines:")
            lines = response.text.split('\n')[:10]
            for line in lines:
                print(line)
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text[:500])
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_metrics()

