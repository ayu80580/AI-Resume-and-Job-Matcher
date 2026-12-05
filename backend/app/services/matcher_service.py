"""Service for resume-job matching using ML model."""

import sys
import os
from typing import Optional

# Add ml_model to path
ML_MODEL_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "ml_model"
)
sys.path.insert(0, ML_MODEL_PATH)

from ml_model.matcher import ResumeJobMatcher, MatchResult as MLMatchResult  # noqa: E402
from app.core.config import settings  # noqa: E402


class MatcherService:
    """Service wrapper for the ML matcher."""

    _instance: Optional["MatcherService"] = None
    _matcher: Optional[ResumeJobMatcher] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._matcher is None:
            self._initialize_matcher()

    def _initialize_matcher(self):
        """Initialize the ML matcher."""
        try:
            self._matcher = ResumeJobMatcher(model_name=settings.ML_MODEL_NAME)
        except Exception as e:
            print(f"Warning: Failed to initialize ML matcher: {e}")
            self._matcher = None

    @property
    def matcher(self) -> Optional[ResumeJobMatcher]:
        """Get the matcher instance."""
        if self._matcher is None:
            self._initialize_matcher()
        return self._matcher

    def is_ready(self) -> bool:
        """Check if matcher is ready."""
        return self._matcher is not None

    def match_text(
        self, resume_text: str, job_description_text: str
    ) -> Optional[MLMatchResult]:
        """Match resume text to job description text."""
        if not self._matcher:
            return None
        return self._matcher.match(resume_text, job_description_text)

    def match_files(
        self, resume_path: str, job_description_path: str
    ) -> Optional[MLMatchResult]:
        """Match resume file to job description file."""
        if not self._matcher:
            return None
        return self._matcher.match_from_files(
            resume_path, job_description_path
        )


# Global service instance
matcher_service = MatcherService()