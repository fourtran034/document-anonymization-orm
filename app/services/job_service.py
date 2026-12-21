from sqlalchemy.exc import IntegrityError

from app.models import AnonymizationJob, JobStatus
from app.repositories.document_repository import DocumentRepository
from app.repositories.job_repository import JobRepository
from app.schemas.job_schema import JobCreate
from app.services.exceptions import (
    DocumentNotFoundError,
    InvalidJobTransitionError,
    JobCompletionBlockedError,
    JobNotFoundError,
)

ALLOWED_TRANSITIONS: dict[JobStatus, set[JobStatus]] = {
    JobStatus.DRAFT: {JobStatus.IN_REVIEW},
    JobStatus.IN_REVIEW: {JobStatus.DRAFT, JobStatus.COMPLETED},
    JobStatus.COMPLETED: set(),
}


class JobService:
    """Business logic for anonymization jobs and review workflow."""

    def __init__(
        self,
        job_repo: JobRepository,
        document_repo: DocumentRepository,
    ) -> None:
        self.job_repo = job_repo
        self.document_repo = document_repo

    def list_jobs(
        self,
        document_id: int | None = None,
        with_candidates: bool = False,
    ) -> list[AnonymizationJob]:
        if document_id is not None:
            if self.document_repo.get_by_id(document_id) is None:
                raise DocumentNotFoundError(document_id)
            return self.job_repo.list_for_document(
                document_id, with_candidates=with_candidates
            )
        return self.job_repo.get_all(with_candidates=with_candidates)

    def get_job(self, job_id: int, with_candidates: bool = False) -> AnonymizationJob:
        job = (
            self.job_repo.get_with_candidates(job_id)
            if with_candidates
            else self.job_repo.get(job_id)
        )
        if job is None:
            raise JobNotFoundError(job_id)
        return job

    def create_job(self, data: JobCreate) -> AnonymizationJob:
        if self.document_repo.get_by_id(data.document_id) is None:
            raise DocumentNotFoundError(data.document_id)
        try:
            job = self.job_repo.create(data.document_id)
            self.job_repo.session.commit()
        except IntegrityError as exc:
            self.job_repo.session.rollback()
            raise DocumentNotFoundError(data.document_id) from exc
        self.job_repo.session.refresh(job)
        return job

    def change_status(self, job_id: int, target: JobStatus) -> AnonymizationJob:
        job = self.get_job(job_id, with_candidates=True)
        if target == job.status:
            return job
        if target not in ALLOWED_TRANSITIONS[job.status]:
            raise InvalidJobTransitionError(job_id, job.status.value, target.value)
        if target == JobStatus.COMPLETED:
            pending = sum(1 for c in job.candidates if c.approved is None)
            if pending > 0:
                raise JobCompletionBlockedError(job_id, pending)
        job.status = target
        self.job_repo.session.commit()
        self.job_repo.session.refresh(job)
        return job

    def complete_job(self, job_id: int) -> AnonymizationJob:
        return self.change_status(job_id, JobStatus.COMPLETED)

    def delete_job(self, job_id: int) -> None:
        job = self.get_job(job_id)
        self.job_repo.delete_instance(job)
        self.job_repo.session.commit()
