from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import JobStatus


class JobSummaryResponse(BaseModel):
    """Compact representation of a job nested in a document response."""

    id: int
    document_id: int
    status: JobStatus

    model_config = ConfigDict(from_attributes=True)


class DocumentBase(BaseModel):
    """Common metadata fields for a document; file contents are never stored."""

    reference: str = Field(min_length=1, max_length=100, examples=['contract-2026-001'])
    sha256: str = Field(
        min_length=64,
        max_length=64,
        pattern=r'^[0-9a-fA-F]{64}$',
        examples=['a' * 64],
    )

    @field_validator('reference')
    @classmethod
    def strip_reference(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('reference must not be blank')
        return cleaned

    @field_validator('sha256')
    @classmethod
    def normalize_sha256(cls, value: str) -> str:
        return value.lower()


class DocumentCreate(DocumentBase):
    """Payload for POST /documents/."""


class DocumentUpdate(DocumentBase):
    """Payload for full replacement (PUT /documents/{id})."""


class DocumentPatch(BaseModel):
    """Payload for partial update (PATCH /documents/{id})."""

    reference: str | None = Field(default=None, min_length=1, max_length=100)
    sha256: str | None = Field(
        default=None,
        min_length=64,
        max_length=64,
        pattern=r'^[0-9a-fA-F]{64}$',
    )

    @field_validator('reference')
    @classmethod
    def strip_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('reference must not be blank')
        return cleaned

    @field_validator('sha256')
    @classmethod
    def normalize_sha256(cls, value: str | None) -> str | None:
        return value.lower() if value is not None else None


class DocumentResponse(DocumentBase):
    """Document metadata returned by the API without nested jobs."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class DocumentWithJobsResponse(DocumentResponse):
    """Document metadata with nested jobs loaded via selectinload."""

    jobs: list[JobSummaryResponse] = Field(default_factory=list)
