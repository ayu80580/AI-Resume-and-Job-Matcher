"""Pydantic schemas for match API."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class MatchRequest(BaseModel):
    """Request schema for matching resume to job description."""

    resume_text: Optional[str] = Field(
        None, description="Resume text content"
    )
    job_description_text: Optional[str] = Field(
        None, description="Job description text content"
    )


class MatchResponse(BaseModel):
    """Response schema for match result."""

    match_score: float = Field(..., description="Overall match score (0-100)")
    matched_skills: List[str] = Field(
        default_factory=list, description="Skills found in both resume and job"
    )
    missing_skills: List[str] = Field(
        default_factory=list, description="Skills in job but not in resume"
    )
    resume_skills: List[str] = Field(
        default_factory=list, description="All skills extracted from resume"
    )
    job_skills: List[str] = Field(
        default_factory=list,
        description="All skills extracted from job description",
    )
    details: Dict[str, Any] = Field(
        default_factory=dict, description="Additional matching details"
    )


class MatchResultSchema(BaseModel):
    """Schema for stored match result."""

    id: int
    resume_filename: str
    job_description_filename: Optional[str]
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    resume_skills: List[str]
    job_skills: List[str]
    details: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    model_loaded: bool