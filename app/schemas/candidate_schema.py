from pydantic import BaseModel, ConfigDict, Field, field_validator


class CandidateBase(BaseModel):
    """Proposed replacement location and neutral token; no raw personal data."""

    location: str = Field(min_length=1, max_length=120, examples=['Абзац 7'])
    category: str = Field(min_length=1, max_length=40, examples=['имя'])
    token: str = Field(min_length=1, max_length=80, examples=['[ЛИЦО-1]'])

    @field_validator('location', 'category', 'token')
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('field must not be blank')
        return cleaned


class CandidateCreate(CandidateBase):
    """Payload for POST /jobs/{job_id}/candidates/."""

    approved: bool | None = None


class CandidateDecisionPatch(BaseModel):
    """Payload for PATCH /candidates/{candidate_id}/decision."""

    approved: bool | None


class CandidateResponse(CandidateBase):
    """Replacement candidate representation returned by the API."""

    id: int
    job_id: int
    approved: bool | None

    model_config = ConfigDict(from_attributes=True)
