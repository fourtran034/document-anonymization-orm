from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.job_repository import JobRepository
from app.services.candidate_service import CandidateService
from app.services.document_service import DocumentService
from app.services.job_service import JobService


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_document_repository(
    session: Session = Depends(get_session),
) -> DocumentRepository:
    return DocumentRepository(session)


def get_job_repository(
    session: Session = Depends(get_session),
) -> JobRepository:
    return JobRepository(session)


def get_candidate_repository(
    session: Session = Depends(get_session),
) -> CandidateRepository:
    return CandidateRepository(session)


def get_document_service(
    document_repo: DocumentRepository = Depends(get_document_repository),
    job_repo: JobRepository = Depends(get_job_repository),
) -> DocumentService:
    return DocumentService(document_repo, job_repo)


def get_job_service(
    job_repo: JobRepository = Depends(get_job_repository),
    document_repo: DocumentRepository = Depends(get_document_repository),
) -> JobService:
    return JobService(job_repo, document_repo)


def get_candidate_service(
    candidate_repo: CandidateRepository = Depends(get_candidate_repository),
    job_repo: JobRepository = Depends(get_job_repository),
) -> CandidateService:
    return CandidateService(candidate_repo, job_repo)
