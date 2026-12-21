import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.db import get_session_factory
from app.main import app


class AnonymizationApiTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(folder.cleanup)
        self.db_url = f'sqlite:///{Path(folder.name) / "api_test.db"}'
        self.env_patcher = patch.dict(os.environ, {'DATABASE_URL': self.db_url})
        self.env_patcher.start()
        self.addCleanup(self.env_patcher.stop)
        command.upgrade(Config('alembic.ini'), 'head')
        self.client = TestClient(app)
        self.addCleanup(self._dispose_factory)

    def _dispose_factory(self):
        get_session_factory(self.db_url).kw['bind'].dispose()
        get_session_factory.cache_clear()

    def test_health(self):
        resp = self.client.get('/health')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['status'], 'ok')

    def test_full_anonymization_review_workflow(self):
        # 1. Create document (uppercase sha256 gets normalized).
        sha = 'A' * 64
        r = self.client.post('/documents/', json={'reference': 'contract-2026-001', 'sha256': sha})
        self.assertEqual(r.status_code, 201)
        doc = r.json()
        self.assertEqual(doc['sha256'], sha.lower())
        doc_id = doc['id']

        # Duplicate reference -> 409.
        r = self.client.post('/documents/', json={'reference': 'contract-2026-001', 'sha256': 'b' * 64})
        self.assertEqual(r.status_code, 409)

        # Invalid sha256 -> 422.
        r = self.client.post('/documents/', json={'reference': 'bad-doc', 'sha256': 'not-a-hash'})
        self.assertEqual(r.status_code, 422)

        # 2. Create job -> draft.
        r = self.client.post('/jobs/', json={'document_id': doc_id})
        self.assertEqual(r.status_code, 201)
        job = r.json()
        self.assertEqual(job['status'], 'draft')
        job_id = job['id']

        # Cannot delete document with jobs -> 409.
        self.assertEqual(self.client.delete(f'/documents/{doc_id}').status_code, 409)

        # Cannot jump draft -> completed -> 409.
        self.assertEqual(
            self.client.patch(f'/jobs/{job_id}/status', json={'status': 'completed'}).status_code,
            409,
        )

        # 3. Add two synthetic candidates (no personal data).
        c1 = self.client.post(
            f'/jobs/{job_id}/candidates/',
            json={'location': 'Абзац 3', 'category': 'имя', 'token': '[ЛИЦО-1]'},
        )
        c2 = self.client.post(
            f'/jobs/{job_id}/candidates/',
            json={'location': 'Таблица 1, строка 2', 'category': 'телефон', 'token': '[ТЕЛ-1]'},
        )
        self.assertEqual(c1.status_code, 201)
        self.assertEqual(c2.status_code, 201)
        c1_id, c2_id = c1.json()['id'], c2.json()['id']

        # 4. Reviewing first candidate moves job from draft to in_review automatically.
        r = self.client.patch(f'/candidates/{c1_id}/decision', json={'approved': True})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()['approved'])
        self.assertEqual(self.client.get(f'/jobs/{job_id}').json()['status'], 'in_review')

        # Completing with unreviewed c2 -> 409.
        r = self.client.post(f'/jobs/{job_id}/complete')
        self.assertEqual(r.status_code, 409)
        self.assertIn('unreviewed', r.json()['detail'])

        # 5. Reject c2 (false positive) and complete job.
        r = self.client.patch(f'/candidates/{c2_id}/decision', json={'approved': False})
        self.assertEqual(r.status_code, 200)
        r = self.client.post(f'/jobs/{job_id}/complete')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'completed')

        # Completed job is immutable -> 409.
        self.assertEqual(
            self.client.patch(f'/candidates/{c1_id}/decision', json={'approved': False}).status_code,
            409,
        )
        self.assertEqual(
            self.client.post(
                f'/jobs/{job_id}/candidates/',
                json={'location': 'Абзац 9', 'category': 'адрес', 'token': '[АДР-1]'},
            ).status_code,
            409,
        )
        self.assertEqual(
            self.client.patch(f'/jobs/{job_id}/status', json={'status': 'in_review'}).status_code,
            409,
        )

        # Read with selectinload nested entities.
        docs = self.client.get('/documents/?with_jobs=true').json()
        self.assertEqual(len(docs), 1)
        self.assertEqual(len(docs[0]['jobs']), 1)
        jobs = self.client.get(f'/jobs/?document_id={doc_id}&with_candidates=true').json()
        self.assertEqual(len(jobs[0]['candidates']), 2)

        # PUT / PATCH document.
        r = self.client.patch(f'/documents/{doc_id}', json={'sha256': 'c' * 64})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['sha256'], 'c' * 64)
        r = self.client.put(
            f'/documents/{doc_id}',
            json={'reference': 'contract-2026-001-upd', 'sha256': 'd' * 64},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['reference'], 'contract-2026-001-upd')

        # Delete job cascades candidates, then document can be deleted.
        self.assertEqual(self.client.delete(f'/jobs/{job_id}').status_code, 204)
        self.assertEqual(self.client.get(f'/jobs/{job_id}').status_code, 404)
        self.assertEqual(self.client.delete(f'/documents/{doc_id}').status_code, 204)
        self.assertEqual(self.client.get(f'/documents/{doc_id}').status_code, 404)

    def test_not_found_and_missing_foreign_keys(self):
        self.assertEqual(self.client.get('/documents/999').status_code, 404)
        self.assertEqual(self.client.get('/jobs/999').status_code, 404)
        self.assertEqual(self.client.post('/jobs/', json={'document_id': 999}).status_code, 404)
        self.assertEqual(
            self.client.post(
                '/jobs/999/candidates/',
                json={'location': 'Абзац 1', 'category': 'имя', 'token': '[ЛИЦО-1]'},
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.patch('/candidates/999/decision', json={'approved': True}).status_code,
            404,
        )
