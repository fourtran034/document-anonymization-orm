from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_document_service
from app.schemas.document_schema import (
    DocumentCreate,
    DocumentPatch,
    DocumentResponse,
    DocumentUpdate,
    DocumentWithJobsResponse,
)
from app.services.document_service import DocumentService

router = APIRouter(prefix='/documents', tags=['documents'])


@router.get(
    '/',
    response_model=list[DocumentWithJobsResponse],
    summary='Список документов',
)
def list_documents(
    with_jobs: bool = Query(
        default=False,
        description='Подгрузить связанные задания одним запросом (selectinload)',
    ),
    service: DocumentService = Depends(get_document_service),
):
    return service.list_documents(with_jobs=with_jobs)


@router.get(
    '/{document_id}',
    response_model=DocumentWithJobsResponse,
    summary='Документ по идентификатору',
)
def get_document(
    document_id: int,
    with_jobs: bool = Query(default=False),
    service: DocumentService = Depends(get_document_service),
):
    return service.get_document(document_id, with_jobs=with_jobs)


@router.post(
    '/',
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary='Зарегистрировать метаданные документа',
)
def create_document(
    payload: DocumentCreate,
    service: DocumentService = Depends(get_document_service),
):
    return service.create_document(payload)


@router.put(
    '/{document_id}',
    response_model=DocumentResponse,
    summary='Полное обновление документа',
)
def update_document(
    document_id: int,
    payload: DocumentUpdate,
    service: DocumentService = Depends(get_document_service),
):
    return service.update_document(document_id, payload)


@router.patch(
    '/{document_id}',
    response_model=DocumentResponse,
    summary='Частичное обновление документа',
)
def patch_document(
    document_id: int,
    payload: DocumentPatch,
    service: DocumentService = Depends(get_document_service),
):
    return service.patch_document(document_id, payload)


@router.delete(
    '/{document_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удалить документ (если нет связанных заданий)',
)
def delete_document(
    document_id: int,
    service: DocumentService = Depends(get_document_service),
) -> None:
    service.delete_document(document_id)
