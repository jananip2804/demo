import requests

print("Testing docs:")
r = requests.get("http://localhost:8000/docs")
print("Docs status:", r.status_code)

print("\nTesting text - empty:")
r = requests.post("http://localhost:8000/analyze/text", json={"text": ""})
print("Empty text status:", r.status_code)
print(r.text)

print("\nTesting text - valid (dummy key expects 502):")
r = requests.post("http://localhost:8000/analyze/text", json={"text": "A valid text sample."})
print("Valid text status:", r.status_code)
print(r.text)
