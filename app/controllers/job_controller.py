from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_job_service
from app.schemas.job_schema import (
    JobCreate,
    JobResponse,
    JobStatusUpdate,
    JobWithCandidatesResponse,
)
from app.services.job_service import JobService

router = APIRouter(prefix='/jobs', tags=['jobs'])


@router.get(
    '/',
    response_model=list[JobWithCandidatesResponse],
    summary='Список заданий деперсонификации',
)
def list_jobs(
    document_id: int | None = Query(default=None, gt=0),
    with_candidates: bool = Query(
        default=False,
        description='Подгрузить кандидатов одним запросом (selectinload)',
    ),
    service: JobService = Depends(get_job_service),
):
    return service.list_jobs(document_id=document_id, with_candidates=with_candidates)


@router.get(
    '/{job_id}',
    response_model=JobWithCandidatesResponse,
    summary='Задание по идентификатору',
)
def get_job(
    job_id: int,
    with_candidates: bool = Query(default=True),
    service: JobService = Depends(get_job_service),
):
    return service.get_job(job_id, with_candidates=with_candidates)


@router.post(
    '/',
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary='Создать задание в статусе draft',
)
def create_job(
    payload: JobCreate,
    service: JobService = Depends(get_job_service),
):
    return service.create_job(payload)


@router.patch(
    '/{job_id}/status',
    response_model=JobResponse,
    summary='Сменить статус задания по правилам переходов',
)
def update_job_status(
    job_id: int,
    payload: JobStatusUpdate,
    service: JobService = Depends(get_job_service),
):
    return service.change_status(job_id, payload.status)


@router.post(
    '/{job_id}/complete',
    response_model=JobResponse,
    summary='Завершить задание после согласования всех кандидатов',
)
def complete_job(
    job_id: int,
    service: JobService = Depends(get_job_service),
):
    return service.complete_job(job_id)


@router.delete(
    '/{job_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удалить задание вместе с его кандидатами',
)
def delete_job(
    job_id: int,
    service: JobService = Depends(get_job_service),
) -> None:
    service.delete_job(job_id)
