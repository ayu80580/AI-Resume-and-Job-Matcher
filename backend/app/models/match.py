"""Database models for match results."""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from app.db.session import Base


class MatchResult(Base):
    """Model for storing match results."""

    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_filename = Column(String(255), nullable=False)
    job_description_filename = Column(String(255), nullable=True)
    match_score = Column(Float, nullable=False)
    matched_skills = Column(JSON, nullable=True)
    missing_skills = Column(JSON, nullable=True)
    resume_skills = Column(JSON, nullable=True)
    job_skills = Column(JSON, nullable=True)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self):
        """Convert to dictionary."""
        created_at = None
        if self.created_at:
            created_at = self.created_at.isoformat()
        return {
            "id": self.id,
            "resume_filename": self.resume_filename,
            "job_description_filename": self.job_description_filename,
            "match_score": self.match_score,
            "matched_skills": self.matched_skills,
            "missing_skills": self.missing_skills,
            "resume_skills": self.resume_skills,
            "job_skills": self.job_skills,
            "details": self.details,
            "created_at": created_at,
        }