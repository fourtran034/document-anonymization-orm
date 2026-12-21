from sqlalchemy.exc import IntegrityError

from app.models import Document
from app.repositories.document_repository import DocumentRepository
from app.repositories.job_repository import JobRepository
from app.schemas.document_schema import DocumentCreate, DocumentPatch, DocumentUpdate
from app.services.exceptions import (
    DocumentHasJobsError,
    DocumentNotFoundError,
    DocumentReferenceConflictError,
)


class DocumentService:
    """Business logic for document metadata; owns commit/rollback."""

    def __init__(
        self,
        document_repo: DocumentRepository,
        job_repo: JobRepository,
    ) -> None:
        self.document_repo = document_repo
        self.job_repo = job_repo

    def list_documents(self, with_jobs: bool = False) -> list[Document]:
        if with_jobs:
            return self.document_repo.get_all_with_jobs()
        return self.document_repo.get_all()

    def get_document(self, document_id: int, with_jobs: bool = False) -> Document:
        document = (
            self.document_repo.get_by_id_with_jobs(document_id)
            if with_jobs
            else self.document_repo.get_by_id(document_id)
        )
        if document is None:
            raise DocumentNotFoundError(document_id)
        return document

    def create_document(self, data: DocumentCreate) -> Document:
        if self.document_repo.get_by_reference(data.reference) is not None:
            raise DocumentReferenceConflictError(data.reference)

        document = Document(reference=data.reference, sha256=data.sha256)
        self.document_repo.add(document)
        try:
            self.document_repo.session.commit()
        except IntegrityError as exc:
            self.document_repo.session.rollback()
            raise DocumentReferenceConflictError(data.reference) from exc
        self.document_repo.session.refresh(document)
        return document

    def update_document(self, document_id: int, data: DocumentUpdate) -> Document:
        document = self.get_document(document_id)
        if data.reference != document.reference:
            existing = self.document_repo.get_by_reference(data.reference)
            if existing is not None and existing.id != document_id:
                raise DocumentReferenceConflictError(data.reference)
        document.reference = data.reference
        document.sha256 = data.sha256
        try:
            self.document_repo.session.commit()
        except IntegrityError as exc:
            self.document_repo.session.rollback()
            raise DocumentReferenceConflictError(data.reference) from exc
        self.document_repo.session.refresh(document)
        return document

    def patch_document(self, document_id: int, data: DocumentPatch) -> Document:
        document = self.get_document(document_id)
        if data.reference is not None and data.reference != document.reference:
            existing = self.document_repo.get_by_reference(data.reference)
            if existing is not None and existing.id != document_id:
                raise DocumentReferenceConflictError(data.reference)
            document.reference = data.reference
        if data.sha256 is not None:
            document.sha256 = data.sha256
        try:
            self.document_repo.session.commit()
        except IntegrityError as exc:
            self.document_repo.session.rollback()
            if data.reference is not None:
                raise DocumentReferenceConflictError(data.reference) from exc
            raise
        self.document_repo.session.refresh(document)
        return document

    def delete_document(self, document_id: int) -> None:
        document = self.get_document(document_id)
        if self.job_repo.list_for_document(document_id):
            raise DocumentHasJobsError(document_id)
        self.document_repo.delete(document)
        try:
            self.document_repo.session.commit()
        except IntegrityError as exc:
            self.document_repo.session.rollback()
            raise DocumentHasJobsError(document_id) from exc
