# Aadhaar Fraud Detector

A web-based application to detect potential fraud in Aadhaar cards using OCR and basic validation rules.

## Features

- Extract text from Aadhaar images using **EasyOCR**.
- Validate key Aadhaar details:
  - Header: "Government of India"
  - Aadhaar number (12 digits)
  - Name, Date of Birth (DOB), and Gender
- Provides a fraud likelihood report:
  - ✅ Likely Genuine
  - ❌ Possible Fraud Detected
- Simple web interface powered by **Flask**.
- Attractive background for better user experience.

## Installation
flask
easyocr
fuzzywuzzy
opencv-python
python-Levenshtein (optional, speeds up fuzzywuzzy)

python3 app.py
