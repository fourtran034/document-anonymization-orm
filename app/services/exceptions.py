class DomainError(Exception):
    """Base class for domain/business-rule exceptions."""


class DocumentNotFoundError(DomainError):
    def __init__(self, document_id: int) -> None:
        self.document_id = document_id
        super().__init__(f'Document {document_id} not found')


class DocumentReferenceConflictError(DomainError):
    def __init__(self, reference: str) -> None:
        self.reference = reference
        super().__init__(f'Document reference {reference!r} is already registered')


class DocumentHasJobsError(DomainError):
    def __init__(self, document_id: int) -> None:
        self.document_id = document_id
        super().__init__(f'Document {document_id} has linked jobs and cannot be deleted')


class JobNotFoundError(DomainError):
    def __init__(self, job_id: int) -> None:
        self.job_id = job_id
        super().__init__(f'Anonymization job {job_id} not found')


class InvalidJobTransitionError(DomainError):
    def __init__(self, job_id: int, current: str, target: str) -> None:
        self.job_id = job_id
        self.current = current
        self.target = target
        super().__init__(f'Job {job_id} cannot transition from {current} to {target}')


class JobCompletionBlockedError(DomainError):
    def __init__(self, job_id: int, pending_count: int) -> None:
        self.job_id = job_id
        self.pending_count = pending_count
        super().__init__(
            f'Job {job_id} has {pending_count} unreviewed candidate(s) and cannot be completed'
        )


class JobImmutableError(DomainError):
    def __init__(self, job_id: int) -> None:
        self.job_id = job_id
        super().__init__(f'Completed job {job_id} cannot be modified')


class CandidateNotFoundError(DomainError):
    def __init__(self, candidate_id: int) -> None:
        self.candidate_id = candidate_id
        super().__init__(f'Replacement candidate {candidate_id} not found')
