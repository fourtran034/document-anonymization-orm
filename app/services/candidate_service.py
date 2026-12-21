from app.models import JobStatus, ReplacementCandidate
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.job_repository import JobRepository
from app.schemas.candidate_schema import CandidateCreate, CandidateDecisionPatch
from app.services.exceptions import (
    CandidateNotFoundError,
    JobImmutableError,
    JobNotFoundError,
)


class CandidateService:
    """Business logic for replacement candidates and human review decisions."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        job_repo: JobRepository,
    ) -> None:
        self.candidate_repo = candidate_repo
        self.job_repo = job_repo

    def list_candidates(self, job_id: int) -> list[ReplacementCandidate]:
        if self.job_repo.get(job_id) is None:
            raise JobNotFoundError(job_id)
        return self.candidate_repo.list_for_job(job_id)

    def create_candidate(self, job_id: int, data: CandidateCreate) -> ReplacementCandidate:
        job = self.job_repo.get(job_id)
        if job is None:
            raise JobNotFoundError(job_id)
        if job.status == JobStatus.COMPLETED:
            raise JobImmutableError(job_id)

        candidate = ReplacementCandidate(
            job_id=job_id,
            location=data.location,
            category=data.category,
            token=data.token,
            approved=data.approved,
        )
        self.candidate_repo.add(candidate)
        if data.approved is not None and job.status == JobStatus.DRAFT:
            job.status = JobStatus.IN_REVIEW
        self.candidate_repo.session.commit()
        self.candidate_repo.session.refresh(candidate)
        return candidate

    def set_decision(
        self, candidate_id: int, data: CandidateDecisionPatch
    ) -> ReplacementCandidate:
        candidate = self.candidate_repo.get_by_id(candidate_id)
        if candidate is None:
            raise CandidateNotFoundError(candidate_id)
        job = self.job_repo.get(candidate.job_id)
        if job is None:
            raise JobNotFoundError(candidate.job_id)
        if job.status == JobStatus.COMPLETED:
            raise JobImmutableError(job.id)

        candidate.approved = data.approved
        if data.approved is not None and job.status == JobStatus.DRAFT:
            job.status = JobStatus.IN_REVIEW
        self.candidate_repo.session.commit()
        self.candidate_repo.session.refresh(candidate)
        return candidate

    def delete_candidate(self, candidate_id: int) -> None:
        candidate = self.candidate_repo.get_by_id(candidate_id)
        if candidate is None:
            raise CandidateNotFoundError(candidate_id)
        job = self.job_repo.get(candidate.job_id)
        if job is None:
            raise JobNotFoundError(candidate.job_id)
        if job.status == JobStatus.COMPLETED:
            raise JobImmutableError(job.id)
        self.candidate_repo.delete(candidate)
        self.candidate_repo.session.commit()
