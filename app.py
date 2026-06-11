from flask import Flask, render_template, request
import google.generativeai as genai
from PyPDF2 import PdfReader
import os

app = Flask(__name__)

# ==========================================
# GEMINI API CONFIGURATION
# ==========================================

API_KEY = os.getenv("GEMINI_API_KEY")

print("API KEY FOUND:", bool(API_KEY))

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

# ==========================================
# UPLOAD FOLDER
# ==========================================

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ==========================================
# EMERGENCY KEYWORDS
# ==========================================

emergency_words = [
    "chest pain",
    "difficulty breathing",
    "stroke",
    "heart attack",
    "unconscious",
    "severe bleeding",
    "loss of consciousness",
    "suicidal thoughts"
]

# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET", "POST"])
def home():

    result = ""

    if request.method == "POST":

        symptoms = request.form.get("symptoms", "").strip()

        # ==================================
        # EMERGENCY DETECTION
        # ==================================

        for word in emergency_words:

            if word in symptoms.lower():

                result = f"""
🚨 EMERGENCY WARNING

The symptom "{word}" may indicate a serious medical condition.

Please seek immediate medical attention immediately.

This AI Assistant cannot provide emergency treatment.

⚠ Call emergency services or visit the nearest hospital.
"""

                return render_template(
                    "index.html",
                    result=result
                )

        # ==================================
        # FILE UPLOAD
        # ==================================

        uploaded_file = request.files.get("report")

        if uploaded_file and uploaded_file.filename != "":

            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"],
                uploaded_file.filename
            )

            uploaded_file.save(filepath)

            try:

                if uploaded_file.filename.lower().endswith(".pdf"):

                    report_text = ""

                    reader = PdfReader(filepath)

                    for page in reader.pages:

                        text = page.extract_text()

                        if text:
                            report_text += text

                    prompt = f"""
You are a responsible AI Medical Report Assistant.

Analyze this report and provide:

1. Simple Summary
2. Important Findings
3. Possible Meaning
4. Questions to Ask Doctor
5. Lifestyle Suggestions

Rules:
- Educational purposes only
- No final diagnosis
- Recommend professional consultation

Medical Report:

{report_text}
"""

                    response = model.generate_content(prompt)

                    result = response.text

                else:

                    result = """
❌ Unsupported File Type

Please upload only PDF files.
"""

            except Exception as e:

                print("PDF ERROR:", e)

                result = f"Error: {str(e)}"

            finally:

                if os.path.exists(filepath):
                    os.remove(filepath)

        # ==================================
        # SYMPTOM ANALYSIS
        # ==================================

        elif symptoms:

            prompt = f"""
You are an AI Medical Assistant.

Symptoms:
{symptoms}

Provide:

1. Symptom Explanation
2. Possible Causes
3. Self-Care Suggestions
4. When to Consult a Doctor
5. Emergency Warning Signs (if any)

Important:
- Educational purposes only
- Do not provide final diagnosis
- Use simple language
- Encourage medical consultation
"""

            try:

                response = model.generate_content(prompt)

                result = response.text

            except Exception as e:

                print("GEMINI ERROR:", e)

                result = f"Error: {str(e)}"

    return render_template(
        "index.html",
        result=result
    )

# ==========================================
# ABOUT PAGE
# ==========================================

@app.route("/about")
def about():
    return render_template("about.html")

# ==========================================
# HEALTH TIPS PAGE
# ==========================================

@app.route("/tips")
def tips():
    return render_template("tips.html")

# ==========================================
# EMERGENCY PAGE
# ==========================================

@app.route("/emergency")
def emergency():
    return render_template("emergency.html")

# ==========================================
# HEART HEALTH PAGE
# ==========================================

@app.route("/heart")
def heart():
    return render_template("heart.html")

# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)