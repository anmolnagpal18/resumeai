# 🚀 AI Resume Matcher (ATS Optimizer)

An advanced, industry-standard Applicant Tracking System (ATS) built with **Django** and **OpenAI**. Align your resume with job descriptions instantly and get professional optimization in PDF format.

---

## 🛠️ Technology Stack
- **Framework**: Django & Django REST Framework (DRF)
- **NLP Engine**: OpenAI `gpt-3.5-turbo` (Full Semantic Analysis)
- **PDF Processing**: `pypdf`, `reportlab` (Generation)
- **DOCX Processing**: `python-docx`
- **Logic**: Python-based Keyword & Stopword Filtering

---

## ✨ Features
1.  **Industry-Standard Scoring**: match percentage calculated based on five weighted pillars:
    -   Keyword Matching (50%)
    -   Job Title Alignment (20%)
    -   Experience Relevance (15%)
    -   Education Match (10%)
    -   Parsability (5%)
2.  **Smart Resume Optimization**: Targeted enhancements that preserve your personal data while injecting high-impact JD keywords.
3.  **Automatic PDF Delivery**: Receive your optimized resume as a professional PDF file, ready for application.
4.  **Telegram Integration**: Complete end-to-end workflow directly in your chat app.

---

## 🔄 Project Workflow
1.  **Input**: User provided a Job Description (text) and a Resume (PDF/DOCX).
2.  **Extraction**: The system extracts clean text from the uploaded file using `pypdf` or `python-docx`.
3.  **Analysis**: 
    -   **Match**: OpenAI analyzes semantic alignment across the 5 weighted pillars.
    -   **Keywords**: System identifies technical and professional gaps by filtering generic filler words.
4.  **Enhancement**: AI performs a "targeted update" on your resume, upgrading phasing and injecting missing keywords.
5.  **Output**: You receive a professional report (Match Score + Advice) or a new **Optimized PDF**.

---

## 🚀 How to Use

### 1. Setup
```bash
# Install all required libraries
pip install django djangorestframework pypdf python-docx openai scikit-learn python-dotenv reportlab

# Configure your environment
# Create a .env file and add your token/key:
# OPENAI_API_KEY=your_key_here
# TELEGRAM_BOT_TOKEN=your_token_here

# Run migrations
python manage.py migrate
```

### 2. Using the Telegram Bot (Easiest)
1.  Start the bot: `python manage.py run_bot`.
2.  Send `/start` to your bot.
3.  Choose **'Analyze Resume'** (for scoring) or **'Optimize Resume'** (for a new PDF).
4.  Follow the prompts to send the JD and Resume.

### 3. Using the Web API (Postman)
-   **Match API**: `POST /api/match/`
    -   Params: `resume_file`, `job_description`
-   **Optimize API**: `POST /api/optimize/`
    -   Params: `resume_file`, `job_description` (Returns a PDF download)

---

## 🎓 Next Steps
-   Check the [Walkthrough](file:///C:/Users/anmol%20nagpal/.gemini/antigravity/brain/b03d0af6-cf40-4e57-b158-34bf4cf823a5/walkthrough.md) for detailed implementation notes.
-   Run the server using `python manage.py runserver`.
