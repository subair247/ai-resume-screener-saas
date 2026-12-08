from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.candidate import Candidate
from app.models.job import Job
from app.schemas.screening_schema import JobCreate
from app.services.nlp_pipeline import get_embedding
from app.services.faiss_index import faiss_db
from app.services.ai_service import evaluate_resume_against_jd, generate_interview_questions
from app.services.email_service import send_interview_questions_email

router = APIRouter(prefix="/screening", tags=["Screening & Ranking"])

@router.post("/match")
def match_candidates(job: JobCreate, db: Session = Depends(get_db)):
    all_candidates = db.query(Candidate).all()
    if not all_candidates:
        return {"matched_candidates": []}

    if faiss_db.index.ntotal == 0:
        for cand in all_candidates:
            text_for_embed = f"{cand.skills or ''} {cand.resume_text or ''}".strip()
            if text_for_embed:
                vec = get_embedding(text_for_embed)
                faiss_db.add_vector(vec, {"candidate_id": cand.id})

    job_embedding = get_embedding(job.description)
    results = faiss_db.search(job_embedding, k=max(10, len(all_candidates)))

    seen_ids = set()
    ranked_candidates = []

    for res in results:
        cand_id = res["meta"].get("candidate_id")
        if cand_id in seen_ids:
            continue
        seen_ids.add(cand_id)

        candidate = db.query(Candidate).filter(Candidate.id == cand_id).first()
        if not candidate:
            continue

        # Calibrate cosine similarity (typical 0.25-0.80 range -> 0-100%)
        raw_sim = res.get("similarity", 0.0)
        semantic_score = max(0.0, min(100.0, ((raw_sim - 0.25) / 0.55) * 100.0))

        # Get genuine AI rubric & section breakdown
        ai_eval = evaluate_resume_against_jd(
            job_description=job.description,
            resume_text=candidate.resume_text or "",
            candidate_skills=candidate.skills or "",
        )

        # Blend 30% semantic vector similarity + 70% strict AI rubric evaluation
        final_score = round((0.30 * semantic_score) + (0.70 * ai_eval["overall_score"]), 1)
        final_score = max(0.0, min(100.0, final_score))

        candidate.score = final_score / 100.0
        db.commit()

        ranked_candidates.append({
            "candidate_id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "score": final_score,
            "summary_score": ai_eval["summary_score"],
            "skills_score": ai_eval["skills_score"],
            "projects_score": ai_eval["projects_score"],
            "experience_score": ai_eval["experience_score"],
            "skills": [s.strip() for s in candidate.skills.split(",") if s.strip()] if candidate.skills else [],
            "missing_keywords": ai_eval["missing_keywords"],
            "recommendation": ai_eval["recommendation"],
        })

    ranked_candidates.sort(key=lambda x: x["score"], reverse=True)
    return {"matched_candidates": ranked_candidates}


@router.post("/generate-questions/{candidate_id}")
def get_candidate_questions(candidate_id: int, job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    try:
        questions = generate_interview_questions(job.description, candidate.resume_text)
        return {"candidate_id": candidate.id, "candidate_name": candidate.name, "interview_questions": questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-questions-email/{candidate_id}")
def send_questions_email(candidate_id: int, job_id: int = Query(...), email: str = Query(...), db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    try:
        questions = generate_interview_questions(job.description, candidate.resume_text)
        success = send_interview_questions_email(email, candidate.name, questions)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to send email via SMTP")
        return {"message": "Email sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))