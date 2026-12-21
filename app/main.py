from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.controllers import (
    candidate_controller,
    document_controller,
    job_controller,
)
from app.services.exceptions import (
    CandidateNotFoundError,
    DocumentHasJobsError,
    DocumentNotFoundError,
    DocumentReferenceConflictError,
    InvalidJobTransitionError,
    JobCompletionBlockedError,
    JobImmutableError,
    JobNotFoundError,
)

app = FastAPI(
    title='Document Anonymization REST API',
    description=(
        'Лабораторная работа №5 по КПиР: слои контроллеров, схем и сервисов '
        'поверх ORM-слоя хранения метаданных согласования замен в DOCX. '
        'Исходные файлы и персональные данные не хранятся.'
    ),
    version='1.0.0',
)

app.include_router(document_controller.router)
app.include_router(job_controller.router)
app.include_router(candidate_controller.router)


@app.get('/health', tags=['system'], summary='Проверка доступности сервиса')
def health():
    return {'status': 'ok', 'service': 'document-anonymization-api'}


@app.exception_handler(DocumentNotFoundError)
async def document_not_found_handler(_: Request, exc: DocumentNotFoundError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={'detail': str(exc)})


@app.exception_handler(JobNotFoundError)
async def job_not_found_handler(_: Request, exc: JobNotFoundError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={'detail': str(exc)})


@app.exception_handler(CandidateNotFoundError)
async def candidate_not_found_handler(_: Request, exc: CandidateNotFoundError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={'detail': str(exc)})


@app.exception_handler(DocumentReferenceConflictError)
async def document_conflict_handler(_: Request, exc: DocumentReferenceConflictError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={'detail': str(exc)})


@app.exception_handler(DocumentHasJobsError)
async def document_has_jobs_handler(_: Request, exc: DocumentHasJobsError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={'detail': str(exc)})


@app.exception_handler(InvalidJobTransitionError)
async def invalid_transition_handler(_: Request, exc: InvalidJobTransitionError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={'detail': str(exc)})


@app.exception_handler(JobCompletionBlockedError)
async def completion_blocked_handler(_: Request, exc: JobCompletionBlockedError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={'detail': str(exc)})


@app.exception_handler(JobImmutableError)
async def job_immutable_handler(_: Request, exc: JobImmutableError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={'detail': str(exc)})
