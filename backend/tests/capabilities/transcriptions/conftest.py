from collections.abc import Iterator

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.capabilities.transcriptions.http import router
from app.capabilities.transcriptions.service import TranscriptionService


@pytest.fixture
def provider_requests() -> list[httpx2.Request]:
    return []


@pytest.fixture
def client(provider_requests: list[httpx2.Request]) -> Iterator[TestClient]:
    def send(request: httpx2.Request) -> httpx2.Response:
        provider_requests.append(request)
        return httpx2.Response(200, json={"text": "  Hallo 世界  "})

    provider = httpx2.AsyncClient(transport=httpx2.MockTransport(send))
    service = TranscriptionService("test-key", "gpt-transcribe", http_client=provider)
    app = FastAPI()
    app.state.transcription_service = service
    app.include_router(router)
    with TestClient(app) as test_client:
        yield test_client
