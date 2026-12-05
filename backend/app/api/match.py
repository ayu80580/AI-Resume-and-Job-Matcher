"""API routes for resume-job matching."""

import os
import uuid
import aiofiles
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session
from typing import List

from app.core.config import settings
from app.db.session import get_db
from app.models.match import MatchResult as MatchResultModel
from app.schemas.match import (
    MatchRequest,
    MatchResponse,
    MatchResultSchema,
    HealthResponse,
)
from app.services.matcher_service import matcher_service

router = APIRouter(prefix="/api/v1", tags=["matching"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        model_loaded=matcher_service.is_ready(),
    )


@router.post("/match/text", response_model=MatchResponse)
async def match_text(request: MatchRequest):
    """Match resume text to job description text."""
    if not matcher_service.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model not loaded",
        )

    if not request.resume_text or not request.job_description_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both resume_text and job_description_text are required",
        )

    result = matcher_service.match_text(
        request.resume_text, request.job_description_text
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Matching failed",
        )

    return MatchResponse(
        match_score=result.match_score,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        resume_skills=result.resume_skills,
        job_skills=result.job_skills,
        details=result.details,
    )


@router.post("/match/files", response_model=MatchResponse)
async def match_files(
    resume_file: UploadFile = File(...),
    job_description_file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Match resume file to job description file."""
    if not matcher_service.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model not loaded",
        )

    # Validate file extensions
    resume_ext = os.path.splitext(resume_file.filename)[1].lower()
    job_ext = os.path.splitext(job_description_file.filename)[1].lower()

    allowed = settings.ALLOWED_EXTENSIONS
    if resume_ext not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Resume file type not allowed. Allowed: {allowed}",
        )

    if job_ext not in allowed:
        msg = f"Job description file type not allowed. Allowed: {allowed}"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=msg,
        )

    # Save files
    resume_filename = f"{uuid.uuid4()}{resume_ext}"
    job_filename = f"{uuid.uuid4()}{job_ext}"

    resume_path = os.path.join(settings.UPLOAD_DIR, resume_filename)
    job_path = os.path.join(settings.UPLOAD_DIR, job_filename)

    try:
        async with aiofiles.open(resume_path, "wb") as f:
            content = await resume_file.read()
            if len(content) > settings.MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Resume file too large",
                )
            await f.write(content)

        async with aiofiles.open(job_path, "wb") as f:
            content = await job_description_file.read()
            if len(content) > settings.MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Job description file too large",
                )
            await f.write(content)

        # Perform matching
        result = matcher_service.match_files(resume_path, job_path)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Matching failed",
            )

        # Store result in database
        db_result = MatchResultModel(
            resume_filename=resume_file.filename,
            job_description_filename=job_description_file.filename,
            match_score=result.match_score,
            matched_skills=result.matched_skills,
            missing_skills=result.missing_skills,
            resume_skills=result.resume_skills,
            job_skills=result.job_skills,
            details=result.details,
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)

        return MatchResponse(
            match_score=result.match_score,
            matched_skills=result.matched_skills,
            missing_skills=result.missing_skills,
            resume_skills=result.resume_skills,
            job_skills=result.job_skills,
            details=result.details,
        )

    finally:
        # Clean up uploaded files
        for path in [resume_path, job_path]:
            if os.path.exists(path):
                os.remove(path)


@router.get("/matches", response_model=List[MatchResultSchema])
async def get_matches(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    """Get recent match results."""
    matches = (
        db.query(MatchResultModel)
        .order_by(MatchResultModel.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return matches


@router.get("/matches/{match_id}", response_model=MatchResultSchema)
async def get_match(match_id: int, db: Session = Depends(get_db)):
    """Get a specific match result by ID."""
    match = (
        db.query(MatchResultModel)
        .filter(MatchResultModel.id == match_id)
        .first()
    )
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )
    return match