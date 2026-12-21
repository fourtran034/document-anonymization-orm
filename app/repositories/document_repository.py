from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Document


class DocumentRepository:
    """Data access for document metadata; caller owns the transaction."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, document_id: int) -> Document | None:
        return self.session.get(Document, document_id)

    def get_by_id_with_jobs(self, document_id: int) -> Document | None:
        stmt = (
            select(Document)
            .where(Document.id == document_id)
            .options(selectinload(Document.jobs))
        )
        return self.session.scalars(stmt).one_or_none()

    def get_by_reference(self, reference: str) -> Document | None:
        stmt = select(Document).where(Document.reference == reference)
        return self.session.scalars(stmt).one_or_none()

    def get_all(self) -> list[Document]:
        stmt = select(Document).order_by(Document.id)
        return list(self.session.scalars(stmt))

    def get_all_with_jobs(self) -> list[Document]:
        stmt = (
            select(Document)
            .options(selectinload(Document.jobs))
            .order_by(Document.id)
        )
        return list(self.session.scalars(stmt))

    def add(self, document: Document) -> None:
        self.session.add(document)

    def delete(self, document: Document) -> None:
        self.session.delete(document)
