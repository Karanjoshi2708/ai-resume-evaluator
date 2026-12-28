from pathlib import Path

from fastapi import APIRouter, Cookie, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models import Evaluation, Resume, User
from app.schemas import (
    EvaluationHistoryItem,
    EvaluationRequest,
    EvaluationResponse,
    ResumeUploadResponse,
)
from app.services.ai_evaluator import evaluate
from app.services.resume_parser import save_upload
from resume_pars import read_resume
from app.rate_limit import limiter


router = APIRouter(prefix="/resumes", tags=["Resumes"])


def get_current_user(
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not access_token:
        raise HTTPException(status_code=401, detail="Authentication required")
    user_id = decode_access_token(access_token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@router.post("/upload", response_model=ResumeUploadResponse)
@limiter.limit("10/minute")
def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved_path, safe_name = save_upload(file)
    original_name = Path(file.filename or "resume").name
    resume = Resume(
        user_id=user.id,
        filename=original_name,
        file_path=str(saved_path),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return ResumeUploadResponse.model_validate(resume)


@router.post("/evaluate", response_model=EvaluationResponse)
@limiter.limit("5/minute")
def evaluate_resume(
    request: Request,
    payload: EvaluationRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(
        Resume.id == payload.resume_id,
        Resume.user_id == user.id,
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    try:
        resume_text = read_resume(resume.file_path)
        result = evaluate(resume_text, payload.job_description)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="The AI evaluation service could not complete the request",
        ) from exc

    evaluation = Evaluation(
        user_id=user.id,
        resume_id=resume.id,
        job_description=payload.job_description,
        evaluation_result=result.model_dump(),
    )
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)

    return EvaluationResponse(
        id=evaluation.id,
        resume_id=resume.id,
        filename=resume.filename,
        job_description=evaluation.job_description,
        evaluation_result=result,
        created_at=evaluation.created_at,
    )


@router.get("/history", response_model=list[EvaluationHistoryItem])
def evaluation_history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user.id)
        .order_by(Evaluation.created_at.desc())
        .all()
    )

    items = []
    for item in evaluations:
        resume = db.query(Resume).filter(Resume.id == item.resume_id).first()
        items.append(
            EvaluationHistoryItem(
                id=item.id,
                resume_id=item.resume_id,
                filename=resume.filename if resume else "Deleted resume",
                score=float(item.evaluation_result.get("score", 0)),
                created_at=item.created_at,
            )
        )
    return items


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def get_evaluation(
    evaluation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    evaluation = db.query(Evaluation).filter(
        Evaluation.id == evaluation_id,
        Evaluation.user_id == user.id,
    ).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    resume = db.query(Resume).filter(Resume.id == evaluation.resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    return EvaluationResponse(
        id=evaluation.id,
        resume_id=resume.id,
        filename=resume.filename,
        job_description=evaluation.job_description,
        evaluation_result=evaluation.evaluation_result,
        created_at=evaluation.created_at,
    )


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == user.id,
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    from pathlib import Path
    Path(resume.file_path).unlink(missing_ok=True)
    db.delete(resume)
    db.commit()
    return {"message": "Resume and its evaluations deleted"}
