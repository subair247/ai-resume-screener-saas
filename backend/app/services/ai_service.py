import json
import os
import re
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

def _get_gemini_model(json_mode: bool = False):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")
    genai.configure(api_key=api_key)
    config = {"temperature": 0.0 if json_mode else 0.4}
    if json_mode:
        config["response_mime_type"] = "application/json"
    return genai.GenerativeModel("gemini-2.5-flash", generation_config=config)

def evaluate_resume_against_jd(job_description: str, resume_text: str, candidate_skills: str = "") -> dict:
    prompt = f"""
    You are a strict, objective ATS and Senior Technical Recruiter.
    First extract concrete evidence from the Candidate Resume against the Job Description, then score each section strictly from 0 to 100.

    Scoring Rubric:
    - 0-30: Wrong domain or almost no required skills/experience (e.g., non-tech MBA/HR resume for an AI/ML role, or vice versa).
    - 31-60: Partial transferable skills, missing core technical requirements or projects.
    - 61-85: Strong match with most required skills, relevant projects, and appropriate background.
    - 86-100: Exceptional match where nearly every requirement is explicitly proven with hands-on evidence.
    - If a section (like Projects or Experience) is missing or irrelevant to the JD, score that section below 25.

    Job Description:
    {job_description[:4000]}

    Extracted Candidate Skills:
    {candidate_skills[:1000]}

    Candidate Resume:
    {resume_text[:6000]}

    Return ONLY valid JSON with this exact schema:
    {{
        "matched_skills": [<skills explicitly present in both JD and resume>],
        "missing_keywords": [<up to 6 critical JD skills/terms absent from resume>],
        "summary_score": <number 0-100>,
        "skills_score": <number 0-100>,
        "projects_score": <number 0-100>,
        "experience_score": <number 0-100>,
        "recommendation": "<1-2 concise, specific sentences on how to improve fit for this role>"
    }}
    """

    try:
        model = _get_gemini_model(json_mode=True)
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        raw_text = re.sub(r"^```json\s*|\s*```$", "", raw_text)
        data = json.loads(raw_text)

        def clamp(val, default=0.0):
            try:
                return round(max(0.0, min(100.0, float(val))), 1)
            except (TypeError, ValueError):
                return default

        summary_s = clamp(data.get("summary_score"))
        skills_s = clamp(data.get("skills_score"))
        projects_s = clamp(data.get("projects_score"))
        experience_s = clamp(data.get("experience_score"))

        overall_s = round(
            (0.40 * skills_s)
            + (0.25 * projects_s)
            + (0.25 * experience_s)
            + (0.10 * summary_s),
            1,
        )

        return {
            "overall_score": overall_s,
            "summary_score": summary_s,
            "skills_score": skills_s,
            "projects_score": projects_s,
            "experience_score": experience_s,
            "missing_keywords": [str(k) for k in data.get("missing_keywords", [])][:6],
            "recommendation": str(data.get("recommendation", "Tailor your skills and projects to match the job description.")),
        }
    except Exception as e:
        print(f"[ai_service] Gemini evaluation failed, using lexical fallback: {e}")
        stopwords = {"with", "that", "this", "from", "have", "will", "your", "work", "team", "role", "strong", "using", "experience", "years"}
        jd_terms = {w for w in re.findall(r"\b[a-zA-Z]{3,}\b", job_description.lower()) if w not in stopwords}
        res_text = f"{candidate_skills} {resume_text}".lower()
        matched = [w for w in jd_terms if w in res_text]
        missing = [w for w in jd_terms if w not in res_text][:6]
        ratio = (len(matched) / len(jd_terms)) * 100 if jd_terms else 0.0
        base = round(min(90.0, ratio * 1.4), 1)
        return {
            "overall_score": base,
            "summary_score": base,
            "skills_score": base,
            "projects_score": round(base * 0.9, 1),
            "experience_score": round(base * 0.85, 1),
            "missing_keywords": missing,
            "recommendation": f"Add missing key skills such as {', '.join(missing[:4])}." if missing else "Solid alignment with core terms.",
        }

def generate_interview_questions(job_description: str, resume_text: str):
    model = _get_gemini_model(json_mode=False)

    prompt = f"""
    Based on the following Job Description and Candidate Resume, generate 5 targeted technical interview questions.
    
    Job Description:
    {job_description}
    
    Candidate Resume:
    {resume_text}
    
    Provide the questions clearly in a bulleted list.
    """

    response = model.generate_content(prompt)
    return response.text