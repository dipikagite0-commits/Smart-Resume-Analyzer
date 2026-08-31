from flask import Flask, render_template, request, redirect, session
import os
import re
import joblib
from PyPDF2 import PdfReader
from google import genai

app = Flask(__name__)
app.secret_key = "loop360_secret_key"
# =========================
# ML MODEL
# =========================
ml_model = joblib.load("ML/resume_model.pkl")


# =========================
# UPLOAD FOLDER
# =========================
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================
# GEMINI AI
# =========================
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("WARNING: GEMINI_API_KEY is not set.")

client = genai.Client(api_key=api_key) if api_key else None


# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        if email == "admin@gmail.com" and password == "12345":
            session["logged_in"] = True
            return redirect("/dashboard")

        return """
        <script>
            alert("Invalid email or password!");
            window.location.href="/login";
        </script>
        """

    return render_template("login.html")


# =========================
# DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():
     
    if not session.get("logged_in"):
        return """
        <script>
            alert("Please sign in first!");
            window.location.href="/login";
        </script>
        """

    return render_template("dashboard.html")
# =========================
# ANALYZER PAGE
# =========================
@app.route("/analyzer")
def analyzer():

    if not session.get("logged_in"):
        return """
        <script>
            alert("Please sign in first!");
            window.location.href="/login";
        </script>
        """

    return render_template("analyzer.html")


# =========================
# AI RESUME BUILDER
# =========================
@app.route("/builder")
def builder():

    if not session.get("logged_in"):
        return """
        <script>
            alert("Please sign in first!");
            window.location.href="/login";
        </script>
        """

    return render_template("builder.html")
# =========================
# GENERATE AI RESUME
# =========================
@app.route("/generate_resume", methods=["POST"])
def generate_resume():

    # Check Gemini
    if client is None:
        return """
        <h2>Gemini API Key Missing</h2>
        <p>Please set GEMINI_API_KEY in the terminal.</p>
        <a href="/builder">Back to Resume Builder</a>
        """

    # =========================
    # GET FORM DATA
    # =========================
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    phone = request.form.get("phone", "")
    education = request.form.get("education", "")
    skills = request.form.get("skills", "")
    projects = request.form.get("projects", "")
    experience = request.form.get("experience", "")
    certifications = request.form.get("certifications", "")
    objective = request.form.get("objective", "")

    # =========================
    # GEMINI PROMPT
    # =========================
    prompt = f"""
You are a professional resume writer.

Create a clean, professional and ATS-friendly resume
using ONLY the information provided below.

Do not invent any information.

PERSONAL INFORMATION:
Name: {name}
Email: {email}
Phone: {phone}

EDUCATION:
{education}

SKILLS:
{skills}

PROJECTS:
{projects}

EXPERIENCE:
{experience}

CERTIFICATIONS:
{certifications}

CAREER OBJECTIVE:
{objective}

Create the resume with these sections:

1. NAME AND CONTACT INFORMATION
2. CAREER OBJECTIVE
3. EDUCATION
4. TECHNICAL SKILLS
5. PROJECTS
6. EXPERIENCE
7. CERTIFICATIONS

Keep the resume professional and concise.

Do not add fake achievements,
companies, marks or experience.

If the person is a fresher, clearly present
them as a fresher without inventing experience.
"""

    # =========================
    # GEMINI GENERATION
    # =========================
    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        generated_resume = response.text

    except Exception as e:

        return f"""
        <h2>Gemini Error</h2>
        <p>{str(e)}</p>
        <a href="/builder">Back to Resume Builder</a>
        """

    # =========================
    # GENERATED RESUME PAGE
    # =========================
    return f"""
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Generated Resume</title>

<style>

* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body {{

    background:
    linear-gradient(
        135deg,
        #050827,
        #10194d,
        #07112f
    );

    color: white;

    font-family: Arial, Helvetica, sans-serif;

    min-height: 100vh;

    padding: 35px 20px;

}}

.container {{

    max-width: 1000px;

    margin: auto;

}}

.header {{

    text-align: center;

    margin-bottom: 25px;

}}

.header h1 {{

    color: #20d9ff;

    font-size: 38px;

    margin-bottom: 8px;

}}

.header p {{

    color: #b8c2ed;

}}

.resume-card {{

    background: white;

    color: #222;

    border-radius: 15px;

    padding: 45px;

    box-shadow:
    0 10px 40px rgba(0,0,0,0.3);

}}

.resume-card pre {{

    white-space: pre-wrap;

    word-wrap: break-word;

    font-family:
    Arial,
    Helvetica,
    sans-serif;

    font-size: 15px;

    line-height: 1.8;

}}

.buttons {{

    text-align: center;

    margin-top: 25px;

}}

.btn {{

    display: inline-block;

    padding: 13px 24px;

    margin: 5px;

    border-radius: 10px;

    background:
    linear-gradient(
        90deg,
        #963cff,
        #218cff
    );

    color: white;

    text-decoration: none;

    font-weight: bold;

    border: none;

    cursor: pointer;

}}

.btn:hover {{

    opacity: 0.9;

}}

.footer {{

    text-align: center;

    color: #8792c5;

    margin-top: 20px;

    font-size: 13px;

}}

@media print {{

    body {{
        background: white;
        padding: 0;
    }}

    .header,
    .buttons,
    .footer {{
        display: none;
    }}

    .resume-card {{
        box-shadow: none;
        border-radius: 0;
    }}

}}

</style>

</head>

<body>

<div class="container">

    <div class="header">

        <h1>
            ✨ AI Generated Resume
        </h1>

        <p>
            Created using Gemini AI
        </p>

    </div>


    <div class="resume-card">

        <pre>{generated_resume}</pre>

    </div>


    <div class="buttons">

        <button
            class="btn"
            onclick="window.print()"
        >
            🖨️ Print / Save PDF
        </button>


        <a
            href="/builder"
            class="btn"
        >
            ← Create Another Resume
        </a>


        <a
            href="/dashboard"
            class="btn"
        >
            🏠 Dashboard
        </a>

    </div>


    <div class="footer">

        AI-powered Smart Resume Analyzer

    </div>

</div>

</body>

</html>
"""


# =========================
# ANALYZE RESUME
# =========================
@app.route("/analyze", methods=["POST"])
def analyze():

    # =========================
    # GET JOB ROLE
    # =========================
    job_role = request.form.get("job_role", "").strip()

    if not job_role:
        return """
        <script>
            alert("Please select a job role!");
            window.location.href="/analyzer";
        </script>
        """

    # =========================
    # CHECK FILE
    # =========================
    if "resume" not in request.files:
        return """
        <script>
            alert("Please select a resume!");
            window.location.href="/analyzer";
        </script>
        """

    file = request.files["resume"]

    if file.filename == "":
        return """
        <script>
            alert("Please select a resume!");
            window.location.href="/analyzer";
        </script>
        """

    if not file.filename.lower().endswith(".pdf"):
        return """
        <script>
            alert("Only PDF files are allowed!");
            window.location.href="/analyzer";
        </script>
        """

    # =========================
    # SAVE PDF
    # =========================
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )

    file.save(filepath)

    # =========================
    # EXTRACT PDF TEXT
    # =========================
    try:

        reader = PdfReader(filepath)

        resume_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:
                resume_text += text + "\n"

    except Exception as e:

        return f"""
        <h2>PDF Error</h2>
        <p>{str(e)}</p>
        <a href="/analyzer">Back</a>
        """

    if not resume_text.strip():

        return """
        <script>
            alert("Could not extract text from this PDF!");
            window.location.href="/analyzer";
        </script>
        """

    # =========================
    # CHECK GEMINI
    # =========================
    if client is None:

        return """
        <h2>Gemini API Key Missing</h2>
        <p>Please set GEMINI_API_KEY in the terminal.</p>
        <a href="/analyzer">Back</a>
        """

    # =========================
    # JOB ROLE SKILLS
    # =========================
    job_skills = {

        "Python Developer": [
            "Python",
            "Flask",
            "Django",
            "SQL",
            "Git",
            "REST API"
        ],

        "Java Developer": [
            "Java",
            "OOP",
            "Spring Boot",
            "SQL",
            "JDBC",
            "Git"
        ],

        "Web Developer": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "SQL",
            "Git"
        ],

        "Data Analyst": [
            "Python",
            "SQL",
            "Excel",
            "Pandas",
            "NumPy",
            "Power BI"
        ],

        "Software Developer": [
            "Programming",
            "Python",
            "Java",
            "SQL",
            "Git",
            "Problem Solving"
        ],

        "ML Engineer": [
            "Python",
            "Machine Learning",
            "NumPy",
            "Pandas",
            "Scikit-learn",
            "TensorFlow",
            "Deep Learning"
        ],

        "Full Stack Developer": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Node.js",
            "SQL",
            "Git"
        ]
    }

    required_skills = job_skills.get(
        job_role,
        []
    )

    skills_list = ", ".join(required_skills)

    # =========================
    # GEMINI PROMPT
    # =========================
    prompt = f"""
You are a professional AI Resume Analyzer.

TARGET JOB ROLE:
{job_role}

IMPORTANT JOB SKILLS:
{skills_list}

Analyze the resume specifically for this job role.

We need to calculate a final resume score based on:

1. SKILLS MATCH = 80%
2. PROJECT RELEVANCE = 10%
3. EXPERIENCE RELEVANCE = 10%

Do NOT generate the final score yourself.

Return the following information EXACTLY.

ML_FEATURES:
Skills_Count: <number>
Education_Level: <number>
Experience_Years: <number>
Projects_Count: <number>
Certifications_Count: <number>

JOB_SKILL_MATCH:
Matched_Skills: <number>
Required_Skills: {len(required_skills)}

PROJECT_RELEVANCE:
Relevant_Projects: <number>
Total_Projects: <number>

EXPERIENCE_RELEVANCE:
Relevant_Experience: <number>

Education_Level:
0 = No formal education mentioned
1 = School / 10th / 12th
2 = Diploma
3 = Bachelor's degree
4 = Master's degree
5 = PhD

Rules:

- Skills_Count = number of distinct skills mentioned in the resume.
- Experience_Years = total years of experience. If none, use 0.
- Projects_Count = total number of projects mentioned.
- Certifications_Count = number of certifications.
- Matched_Skills = number of required job skills clearly present in the resume.
- Required_Skills = total required skills listed above.
- Relevant_Projects = number of projects that are relevant to the selected job role.
- Total_Projects = total projects mentioned.
- Relevant_Experience = 1 if the candidate has relevant experience for the selected job role, otherwise 0.
- Do not invent information.
- Count only information actually present in the resume.
- A fresher can have Relevant_Experience = 0.
- Do not generate a final resume score.

After the numerical sections provide:

TARGET JOB ROLE:
{job_role}

DETECTED SKILLS:
List the technical and soft skills detected in the resume.

MATCHED SKILLS:
List the selected job skills that are present in the resume.

MISSING SKILLS:
List important skills required for this job that are missing.

RELEVANT PROJECTS:
List projects relevant to the selected job role.

EXPERIENCE ANALYSIS:
Explain whether the candidate has relevant experience.

STRENGTHS:
Give exactly 4 strengths related to the selected job role.

WEAKNESSES:
Give exactly 3 weaknesses.

IMPROVEMENT SUGGESTIONS:
Give exactly 5 practical suggestions.

RESUME:
{resume_text}
"""
    # =========================
    # GEMINI ANALYSIS
    # =========================
    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        ai_result = response.text or ""

    except Exception as e:

        return f"""
        <h2>Gemini Error</h2>
        <p>{str(e)}</p>
        <a href="/analyzer">Back</a>
        """

    # =========================
    # EXTRACT NUMERICAL VALUES
    # =========================
    def get_number(pattern, text_value, default=0):
        match = re.search(pattern, text_value, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, TypeError):
                return default
        return default

    matched_skills = int(get_number(
        r"Matched_Skills\s*:\s*(\d+)",
        ai_result,
        0
    ))

    total_projects = int(get_number(
        r"Total_Projects\s*:\s*(\d+)",
        ai_result,
        0
    ))

    relevant_projects = int(get_number(
        r"Relevant_Projects\s*:\s*(\d+)",
        ai_result,
        0
    ))

    relevant_experience = int(get_number(
        r"Relevant_Experience\s*:\s*(\d+)",
        ai_result,
        0
    ))

    # Keep values within sensible limits.
    matched_skills = min(
        len(required_skills),
        max(0, matched_skills)
    )

    total_projects = max(0, total_projects)

    relevant_projects = min(
        total_projects,
        max(0, relevant_projects)
    )

    relevant_experience = 1 if relevant_experience > 0 else 0

    # =========================
    # CALCULATE SKILL SCORE
    # =========================
    required_skills_count = len(required_skills)

    if required_skills_count > 0:
        skill_score = (
            matched_skills /
            required_skills_count
        ) * 100
    else:
        skill_score = 0

    skill_score = min(
        100,
        max(0, skill_score)
    )

    # =========================
    # CALCULATE PROJECT SCORE
    # =========================
    if total_projects > 0:
        project_score = (
            relevant_projects /
            total_projects
        ) * 100
    else:
        project_score = 0

    project_score = min(
        100,
        max(0, project_score)
    )

    # =========================
    # EXPERIENCE SCORE
    # =========================
    if relevant_experience > 0:
        experience_score = 100
    else:
        experience_score = 0

    # =========================
    # FINAL SCORE
    # =========================
    final_score = (
        (skill_score * 0.80) +
        (project_score * 0.10) +
        (experience_score * 0.10)
    )

    final_score = round(
        min(100, max(0, final_score)),
        2
    )

    # =========================
    # REMOVE TECHNICAL BLOCKS
    # =========================
    clean_result = re.sub(
        r"ML_FEATURES:.*?(?=JOB_SKILL_MATCH:)",
        "",
        ai_result,
        flags=re.DOTALL
    )

    clean_result = re.sub(
        r"JOB_SKILL_MATCH:.*?(?=PROJECT_RELEVANCE:)",
        "",
        clean_result,
        flags=re.DOTALL
    )

    clean_result = re.sub(
        r"PROJECT_RELEVANCE:.*?(?=EXPERIENCE_RELEVANCE:)",
        "",
        clean_result,
        flags=re.DOTALL
    )

    clean_result = re.sub(
        r"EXPERIENCE_RELEVANCE:.*?(?=TARGET JOB ROLE:)",
        "",
        clean_result,
        flags=re.DOTALL
    )

    # =========================
    # RESULT PAGE
    # =========================
    return f"""
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>AI Resume Analysis</title>

<style>

* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body {{

    background:
    linear-gradient(
        135deg,
        #050827,
        #10194d,
        #07112f
    );

    color: white;

    font-family: Arial, Helvetica, sans-serif;

    min-height: 100vh;

    padding: 35px 20px;
}}

.container {{

    max-width: 1150px;
    margin: auto;
}}

.header {{

    text-align: center;
    margin-bottom: 30px;
}}

.header h1 {{

    color: #20d9ff;
    font-size: 42px;
    margin-bottom: 10px;
}}

.header p {{

    color: #b8c2ed;
    font-size: 17px;
}}

.job-card,
.score-card,
.breakdown-card,
.result-card {{

    background: rgba(18,26,70,0.96);

    border: 1px solid #3e4da0;

    border-radius: 22px;

    padding: 30px;

    margin-bottom: 25px;
}}

.job-card {{

    text-align: center;
}}

.job-title {{

    color: #b8c2ed;
    font-size: 18px;
    margin-bottom: 10px;
}}

.job-role {{

    color: #20d9ff;
    font-size: 28px;
    font-weight: bold;
}}

.score-card {{

    text-align: center;
}}

.score-title {{

    color: #b8c2ed;
    font-size: 18px;
    margin-bottom: 10px;
}}

.score {{

    color: #20d9ff;
    font-size: 65px;
    font-weight: bold;
}}

.score-label {{

    color: #aeb8e8;
    margin-top: 5px;
}}

.breakdown-title {{

    color: #20d9ff;
    font-size: 26px;
    margin-bottom: 20px;
}}

.breakdown {{

    display: grid;

    grid-template-columns:
    repeat(3, 1fr);

    gap: 15px;
}}

.box {{

    background: rgba(5,10,35,0.75);

    border: 1px solid #303d82;

    border-radius: 15px;

    padding: 20px;

    text-align: center;
}}

.box h3 {{

    color: #b8c2ed;

    font-size: 16px;

    margin-bottom: 10px;
}}

.box .number {{

    color: #20d9ff;

    font-size: 30px;

    font-weight: bold;
}}

.result-card {{

    padding: 35px;
}}

.ai-badge {{

    display: inline-block;

    background:
    linear-gradient(
        90deg,
        #963cff,
        #218cff
    );

    padding: 10px 18px;

    border-radius: 25px;

    margin-bottom: 20px;

    font-weight: bold;
}}

.result-title {{

    color: #20d9ff;

    font-size: 30px;

    margin-bottom: 20px;
}}

.result-box {{

    background: rgba(5,10,35,0.75);

    border: 1px solid #303d82;

    border-radius: 16px;

    padding: 25px;
}}

pre {{

    white-space: pre-wrap;

    word-wrap: break-word;

    color: #e5e9ff;

    font-family:
    "Segoe UI",
    Arial,
    sans-serif;

    font-size: 16px;

    line-height: 1.9;
}}

.back {{

    display: inline-block;

    margin-top: 25px;

    padding: 14px 26px;

    background:
    linear-gradient(
        90deg,
        #963cff,
        #218cff
    );

    color: white;

    text-decoration: none;

    border-radius: 11px;

    font-weight: bold;
}}

.footer-note {{

    text-align: center;

    margin-top: 20px;

    color: #8792c5;

    font-size: 13px;
}}

@media (max-width: 700px) {{

    .breakdown {{

        grid-template-columns: 1fr;
    }}
}}

</style>

</head>

<body>

<div class="container">

    <div class="header">

        <h1>
            🤖 AI Resume Analysis
        </h1>

        <p>
            Powered by Gemini AI + Smart Scoring
        </p>

    </div>


    <!-- JOB ROLE -->

    <div class="job-card">

        <div class="job-title">
            🎯 Target Job Role
        </div>

        <div class="job-role">
            {job_role}
        </div>

    </div>


    <!-- FINAL SCORE -->

    <div class="score-card">

        <div class="score-title">
            🧠 Final Resume Score
        </div>

        <div class="score">
            {final_score}
        </div>

        <div class="score-label">
            Score out of 100
        </div>

    </div>


    <!-- SCORE BREAKDOWN -->

    <div class="breakdown-card">

        <div class="breakdown-title">
            📊 Score Breakdown
        </div>

        <div class="breakdown">

            <div class="box">

                <h3>
                    🎯 Skills Match
                    <br>
                    80%
                </h3>

                <div class="number">
                    {round(skill_score, 2)}%
                </div>

            </div>


            <div class="box">

                <h3>
                    💻 Project Relevance
                    <br>
                    10%
                </h3>

                <div class="number">
                    {round(project_score, 2)}%
                </div>

            </div>


            <div class="box">

                <h3>
                    👨‍💻 Experience
                    <br>
                    10%
                </h3>

                <div class="number">
                    {round(experience_score, 2)}%
                </div>

            </div>

        </div>

    </div>


    <!-- GEMINI ANALYSIS -->

    <div class="result-card">

        <div class="ai-badge">
            ✨ Gemini AI Analysis
        </div>

        <h2 class="result-title">
            Resume Analysis Result
        </h2>

        <div class="result-box">

            <pre>{clean_result}</pre>

        </div>

        <a href="/analyzer" class="back">
            ← Analyze Another Resume
        </a>

    </div>


    <div class="footer-note">

        AI-powered Smart Resume Analyzer

    </div>

</div>

</body>

</html>
"""
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)