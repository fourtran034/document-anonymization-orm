from fastapi import APIRouter, Depends, status

from app.dependencies import get_candidate_service
from app.schemas.candidate_schema import (
    CandidateCreate,
    CandidateDecisionPatch,
    CandidateResponse,
)
from app.services.candidate_service import CandidateService

router = APIRouter(tags=['candidates'])


@router.get(
    '/jobs/{job_id}/candidates/',
    response_model=list[CandidateResponse],
    summary='Список кандидатов задания',
)
def list_candidates(
    job_id: int,
    service: CandidateService = Depends(get_candidate_service),
):
    return service.list_candidates(job_id)


@router.post(
    '/jobs/{job_id}/candidates/',
    response_model=CandidateResponse,
    status_code=status.HTTP_201_CREATED,
    summary='Добавить кандидата на замену',
)
def create_candidate(
    job_id: int,
    payload: CandidateCreate,
    service: CandidateService = Depends(get_candidate_service),
):
    return service.create_candidate(job_id, payload)


@router.patch(
    '/candidates/{candidate_id}/decision',
    response_model=CandidateResponse,
    summary='Зафиксировать решение человека по кандидату',
)
def set_candidate_decision(
    candidate_id: int,
    payload: CandidateDecisionPatch,
    service: CandidateService = Depends(get_candidate_service),
):
    return service.set_decision(candidate_id, payload)


@router.delete(
    '/candidates/{candidate_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удалить кандидата на замену',
)
def delete_candidate(
    candidate_id: int,
    service: CandidateService = Depends(get_candidate_service),
) -> None:
    service.delete_candidate(candidate_id)
