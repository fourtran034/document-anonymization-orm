from pydantic import BaseModel, ConfigDict, Field

from app.models import JobStatus
from app.schemas.candidate_schema import CandidateResponse


class JobCreate(BaseModel):
    """Payload for POST /jobs/."""

    document_id: int = Field(gt=0)


class JobStatusUpdate(BaseModel):
    """Payload for PATCH /jobs/{job_id}/status."""

    status: JobStatus


class JobResponse(BaseModel):
    """Anonymization job representation without nested candidates."""

    id: int
    document_id: int
    status: JobStatus

    model_config = ConfigDict(from_attributes=True)


class JobWithCandidatesResponse(JobResponse):
    """Anonymization job with nested candidates loaded via selectinload."""

    candidates: list[CandidateResponse] = Field(default_factory=list)
