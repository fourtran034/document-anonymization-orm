from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ReplacementCandidate


class CandidateRepository:
    """Data access for replacement candidates; caller owns the transaction."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, candidate_id: int) -> ReplacementCandidate | None:
        return self.session.get(ReplacementCandidate, candidate_id)

    def list_for_job(self, job_id: int) -> list[ReplacementCandidate]:
        stmt = (
            select(ReplacementCandidate)
            .where(ReplacementCandidate.job_id == job_id)
            .order_by(ReplacementCandidate.id)
        )
        return list(self.session.scalars(stmt))

    def add(self, candidate: ReplacementCandidate) -> None:
        self.session.add(candidate)

    def delete(self, candidate: ReplacementCandidate) -> None:
        self.session.delete(candidate)
