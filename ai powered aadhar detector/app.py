from flask import Flask, render_template_string, request
import easyocr
import os
import re
from fuzzywuzzy import fuzz  # pip install fuzzywuzzy

app = Flask(__name__)
reader = easyocr.Reader(['en'])

# --- Fraud detection functions ---
def check_header(text):
    header = "GOVERNMENT OF INDIA"
    text_clean = "".join([c for c in text if c.isalnum() or c.isspace()]).upper()
    score = fuzz.partial_ratio(header, text_clean)
    if score < 70:
        return "❌ Missing or unrecognized header"
    return "✅ Header detected"

def check_aadhaar_number(text):
    pattern = r"\b\d{4}\s?\d{4}\s?\d{4}\b"
    if not re.search(pattern, text):
        return "❌ Aadhaar number missing or invalid"
    return "✅ Aadhaar number valid"

def check_name_dob_gender(text):
    dob_pattern = r"\b\d{2}/\d{2}/\d{4}\b"
    gender_keywords = ["MALE", "FEMALE", "OTHER"]

    dob_found = re.search(dob_pattern, text)
    gender_found = any(gender in text.upper() for gender in gender_keywords)
    name_found = any(word.isalpha() and word.isupper() and len(word) > 2 for word in text.split())

    messages = []
    messages.append("✅ Name found" if name_found else "❌ Name missing")
    messages.append("✅ DOB found" if dob_found else "❌ DOB missing or invalid")
    messages.append("✅ Gender found" if gender_found else "❌ Gender missing")
    return messages

def detect_fraud(text):
    results = []
    results.append(check_header(text))
    results.append(check_aadhaar_number(text))
    results.extend(check_name_dob_gender(text))
    
    if any("❌" in r for r in results):
        status = "❌ Possible Fraud Detected"
    else:
        status = "✅ Likely Genuine Aadhaar"
    
    return status, results

# --- Flask routes ---
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files.get('file')
        if file:
            os.makedirs('uploads', exist_ok=True)
            filepath = os.path.join('uploads', file.filename)
            file.save(filepath)
            
            result = reader.readtext(filepath, detail=0)
            text = " ".join(result)
            
            status, checks = detect_fraud(text)
            
            return render_template_string('''
                <html>
                <head>
                    <title>Aadhaar Fraud Detector</title>
                    <style>
                        body {
                            background-image: url('https://www.indiafilings.com/learn/wp-content/uploads/2019/01/Lock-Unlock-Aadhaar-Biometric-Data.jpg');
                            background-size: cover;
                            font-family: Arial, sans-serif;
                            color: white;
                            text-align: center;
                            padding: 50px;
                        }
                        .card {
                            background: rgba(0,0,0,0.7);
                            padding: 30px;
                            border-radius: 15px;
                            display: inline-block;
                            max-width: 700px;
                        }
                        ul {
                            text-align: left;
                        }
                        pre {
                            text-align: left;
                            white-space: pre-wrap;
                            word-wrap: break-word;
                        }
                        a {
                            display: inline-block;
                            margin-top: 20px;
                            padding: 10px 20px;
                            background-color: #ffcc00;
                            color: black;
                            text-decoration: none;
                            border-radius: 10px;
                            font-weight: bold;
                        }
                    </style>
                </head>
                <body>
                    <div class="card">
                        <h2>{{ status }}</h2>
                        <ul>
                            {% for c in checks %}
                                <li>{{ c }}</li>
                            {% endfor %}
                        </ul>
                        <h3>Extracted Text:</h3>
                        <pre>{{ text }}</pre>
                        <a href="/">Check another Aadhaar</a>
                    </div>
                </body>
                </html>
            ''', status=status, checks=checks, text=text)
    
    return '''
        <html>
        <head>
            <title>Aadhaar Fraud Detector</title>
            <style>
                body {
                    background-image: url('https://www.indiafilings.com/learn/wp-content/uploads/2019/01/Lock-Unlock-Aadhaar-Biometric-Data.jpg');
                    background-size: cover;
                    font-family: Arial, sans-serif;
                    color: white;
                    text-align: center;
                    padding: 100px;
                }
                .card {
                    background: rgba(0,0,0,0.7);
                    padding: 40px;
                    border-radius: 15px;
                    display: inline-block;
                }
                input[type=file], input[type=submit] {
                    padding: 10px;
                    margin: 10px;
                    border-radius: 10px;
                    border: none;
                }
                input[type=submit] {
                    background-color: #ffcc00;
                    font-weight: bold;
                    cursor: pointer;
                }
            </style>
        </head>
        <body>
            <div class="card">
                <h2>Aadhaar Fraud Detector</h2>
                <form method="post" enctype="multipart/form-data">
                    <input type="file" name="file" required><br>
                    <input type="submit" value="Check Aadhaar">
                </form>
            </div>
        </body>
        </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)
