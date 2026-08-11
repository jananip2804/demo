import requests

print("Testing image - oversized (>10MB):")
large_data = b"0" * (11 * 1024 * 1024)
r = requests.post("http://localhost:8000/analyze/image", files={"file": ("large.png", large_data, "image/png")})
print("Oversized status:", r.status_code)
print(r.text)

print("\nTesting image - invalid format (text file):")
text_data = b"This is just some text."
r = requests.post("http://localhost:8000/analyze/image", files={"file": ("test.txt", text_data, "text/plain")})
print("Invalid format status:", r.status_code)
print(r.text)

print("\nTesting image - valid format but corrupt content:")
# valid magic number but corrupt data
corrupt_png = b"\x89PNG\r\n\x1a\n" + b"random_corrupt_data"
r = requests.post("http://localhost:8000/analyze/image", files={"file": ("corrupt.png", corrupt_png, "image/png")})
print("Corrupt image status:", r.status_code)
print(r.text)

print("\nTesting image - valid image (dummy key expects 502):")
from PIL import Image
import io
img = Image.new('RGB', (10, 10), color = 'red')
img_byte_arr = io.BytesIO()
img.save(img_byte_arr, format='PNG')
valid_png = img_byte_arr.getvalue()
r = requests.post("http://localhost:8000/analyze/image", files={"file": ("valid.png", valid_png, "image/png")})
print("Valid image status:", r.status_code)
print(r.text)
