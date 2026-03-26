import os
import pypdf
from docx import Document
import re
from openai import OpenAI
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

load_dotenv()

def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
    return text

def calculate_ats_score(resume_text, job_description):
    if not resume_text or not job_description:
        return 0, []

    # 1. Refined Keyword Extraction
    # Added common verbs and query words that are usually not technical keywords
    stop_words = {
        'and', 'the', 'is', 'in', 'to', 'for', 'with', 'on', 'a', 'an', 'candidate', 'ability', 'various', 'appropriate', 
        'strong', 'considered', 'expertise', 'plus', 'preferred', 'why', 'have', 'from', 'this', 'that', 'they', 'their',
        'will', 'can', 'should', 'would', 'could', 'about', 'needed', 'requirements', 'operational'
    }
    jd_words = set(re.findall(r'\b\w{4,}\b', job_description.lower())) # Words at least 4 chars long
    resume_words = set(re.findall(r'\b\w{4,}\b', resume_text.lower()))
    missing_keywords = [w for w in (jd_words - resume_words) if w not in stop_words]
    
    # 2. Industry-Standard AI Scoring (Stricter Alignment)
    api_key = os.getenv("OPENAI_API_KEY")
    final_score = 0
    if api_key:
        client = OpenAI(api_key=api_key)
        prompt = f"""
        Act as a highly strict industry-standard Applicant Tracking System (ATS). 
        Analyze the following Resume against the Job Description and provide a final match percentage (0-100).
        
        SCORING LOGIC:
        1. **Industry/Role Alignment (CRITICAL)**: If the resume industry (e.g., Customer Support) is fundamentally different from the JD industry (e.g., Mechanical Engineering), the TOTAL score CANNOT exceed 30%, regardless of soft skills.
        2. **Hard Skills (50% weighted)**: Must match technical tools, languages, or specific engineering requirements mentioned in the JD.
        3. **Job Title Match (20% weighted)**: How closely the candidate's titles relate to the target role.
        4. **Experience Depth (15% weighted)**: Relevancy of projects and tenure.
        5. **Education & Certs (10% weighted)**: Alignment of degrees and professional certifications.
        6. **Formatting (5% weighted)**: Structure and readability.
        
        CRITICAL: If the candidate lacks the fundamental technical background for the role, be ruthless. A data entry operator applying for a design engineering role should receive 5-15%, not 60%.
        
        Return ONLY the numerical score as a single integer (e.g., 25).
        
        Resume:
        {resume_text[:3000]}
        
        Job Description:
        {job_description[:3000]}
        """
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )
            ai_score_raw = response.choices[0].message.content.strip()
            match = re.search(r'\d+', ai_score_raw)
            if match:
                final_score = int(match.group())
        except Exception as e:
            print(f"AI Score Error: {e}")

    return float(final_score), missing_keywords[:10]

def get_ai_advice(resume_text, job_description):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "OpenAI API key not found. Please provide it to get detailed AI advice."

    client = OpenAI(api_key=api_key)
    
    prompt = f"""
    You are an expert HR and ATS specialist. Compare the following resume with the job description and provide a highly detailed analysis.
    
    Resume:
    {resume_text[:3000]}
    
    Job Description:
    {job_description[:3000]}
    
    Provide the following sections in your response:
    1. 🎯 **Match Summary**: A brief overview of how well the candidate fits the role.
    2. 🛠️ **Missing Skills**: List specific technical and soft skills from the JD that are not present in the resume.
    3. ✍️ **Phrasing & Keyword Optimization**: 
       - Identify specific words or lines in the resume that should be changed and what to change them to.
       - List 5+ high-impact keywords from the JD that should be integrated into the resume.
    4. 🚀 **Project Description Improvements**: 
       - Suggest how to rewrite current projects to better align with the JD requirements.
       - Provide 2-3 specific bullet points use the 'Action Verb + Task + Result' format.
    5. 🎓 **Certifications & Education**: Any specific courses or certifications that would bridge the gap.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling OpenAI API: {e}"

def optimize_resume_content(resume_text, job_description):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "OpenAI API key not found."

    client = OpenAI(api_key=api_key)
    
    prompt = f"""
    You are an expert resume writer. Your task is to ENHANCE the following resume to better match the job description, NOT rewrite it from scratch.
    
    CRITICAL INSTRUCTIONS:
    1. **Preserve User Data**: Keep all original contact info, company names, dates, and core project titles EXACTLY as they are.
    2. **Strategic Keyword Injection**: Naturally integrate 5-8 high-impact keywords from the Job Description into the existing bullet points.
    3. **Upgrade Phrasing**: Improve the "strong verbs" and "action-oriented" language of existing lines without changing the underlying facts.
    4. **Maintain Structure**: Keep the same sections (Skills, Projects, Education, etc.) as the original.
    
    Resume:
    {resume_text[:3000]}
    
    Job Description:
    {job_description[:3000]}
    
    Return the enhanced resume text in a professional, ready-to-use format.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling OpenAI API: {e}"

def generate_resume_pdf(text, output_path):
    """Generates a professional PDF from text using ReportLab."""
    try:
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        styles = getSampleStyleSheet()
        
        # Custom style for resume text
        resume_style = ParagraphStyle(
            'ResumeStyle',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=10
        )
        
        content = []
        # Split text into paragraphs
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                content.append(Spacer(1, 0.1 * inch))
                continue
            
            # Basic styling for headers (bolding lines with few words and no period)
            if len(line.split()) < 5 and not line.endswith('.'):
                style = styles['Heading3']
            else:
                style = resume_style
                
            content.append(Paragraph(line, style))
        
        doc.build(content)
        return True
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return False
