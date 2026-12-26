import asyncio
import json
from http import HTTPStatus

import httpx2
import pytest
from fastapi.testclient import TestClient
from openai import AsyncOpenAI

from app.capabilities.research import http, provider
from app.capabilities.research.config import ResearchSettings, get_research_settings

TASK = {
    "instructions": "Find a public reference about lunar geology.",
    "input": "Return an empty list when no claims are supported.",
    "output_schema": {
        "type": "object",
        "properties": {"findings": {"type": "array", "items": {"type": "string"}}},
        "required": ["findings"],
        "additionalProperties": False,
    },
}
URL = "https://Example.org/Lunar?source=fixture#claim"


@pytest.fixture
def client(app):
    app.dependency_overrides[get_research_settings] = lambda: ResearchSettings(
        _env_file=None,
        research_openai_model="gpt-5.4-mini",
        openai_api_key="provider-fixture",
    )
    return TestClient(app)


def _search(status, sources, search_id="ws_fixture"):
    return {
        "type": "web_search_call",
        "id": search_id,
        "status": status,
        "action": {
            "type": "search",
            "query": "https://unobserved.example",
            "sources": sources,
        },
    }


def _message(output, annotations):
    return {
        "type": "message",
        "id": "msg_fixture",
        "role": "assistant",
        "status": "completed",
        "content": [
            {
                "type": "output_text",
                "text": json.dumps(output),
                "annotations": annotations,
            }
        ],
    }


@pytest.fixture
def openai_fixture(monkeypatch):
    def install(items, *, status="completed", http_status=200):
        requests = []

        def send(request):
            requests.append(json.loads(request.content))
            return httpx2.Response(
                http_status,
                json={
                    "id": "resp_fixture",
                    "object": "response",
                    "created_at": 1780000000,
                    "model": "gpt-5.4-mini",
                    "status": status,
                    "output": items,
                },
            )

        def create_client(**settings):
            assert settings["max_retries"] == 0
            assert settings["timeout"].connect == 5
            return AsyncOpenAI(
                **settings,
                base_url="https://provider.example/v1",
                http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(send)),
            )

        monkeypatch.setattr(provider, "AsyncOpenAI", create_client)
        return requests

    return install


def test_research_returns_only_completed_provider_sources(client, openai_fixture):
    citation_url = "https://example.net/citation"
    output = {"findings": ["https://model-only.example"]}
    urls = [
        URL,
        URL,
        "https://example.org/a%zz",
        "https://%zz",
        "https://u:p@example.org",
        "https://@example.org",
        "relative/path",
    ]
    requests = openai_fixture(
        [
            _search("completed", [{"type": "url", "url": url} for url in urls]),
            _message(
                output,
                [
                    {
                        "type": "url_citation",
                        "url": citation_url,
                        "start_index": 0,
                        "end_index": 3,
                        "title": "Citation",
                    }
                ],
            ),
        ]
    )
    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.OK, result.text
    assert result.json() == {
        "output": output,
        "sources": [{"url": URL}, {"url": citation_url}],
    }
    [request] = requests
    assert request["model"] == "gpt-5.4-mini"
    assert request["store"] is False
    assert request["max_tool_calls"] == 4
    assert request["max_output_tokens"] == 4096
    assert [tool["type"] for tool in request["tools"]] == ["web_search"]
    assert "web_search_call.action.sources" in request["include"]
    assert request["text"]["format"]["schema"] == TASK["output_schema"]
    assert request["text"]["format"]["strict"] is True


def test_completed_empty_research(client, openai_fixture):
    openai_fixture([_search("completed", []), _message({"findings": []}, [])])

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.OK
    assert result.json()["sources"] == []
    assert result.json()["output"] == {"findings": []}


@pytest.mark.parametrize(
    "search_status", [None, "failed", "searching", "in_progress", "unexpected"]
)
def test_research_rejects_uncompleted_search_despite_valid_output(
    client, openai_fixture, search_status
):
    items = [] if search_status is None else [_search(search_status, [])]
    openai_fixture([*items, _message({"findings": []}, [])])

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.BAD_GATEWAY
    assert result.json()["kind"] == "research_failed"


@pytest.mark.parametrize(
    ("status", "output"),
    [
        ("completed", {"findings": [42]}),
        ("incomplete", {"findings": []}),
        ("completed", {"findings": [], "extra": True}),
    ],
)
def test_research_rejects_unusable_provider_output(
    client, openai_fixture, status, output
):
    openai_fixture([_search("completed", []), _message(output, [])], status=status)

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.BAD_GATEWAY
    assert result.json()["kind"] == "research_failed"


def test_research_does_not_retry_sdk_http_errors(client, openai_fixture):
    requests = openai_fixture([], http_status=500)

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.BAD_GATEWAY
    assert result.json()["kind"] == "research_failed"
    assert len(requests) == 1


@pytest.mark.parametrize(
    "configuration",
    [
        {"openai_api_key": None},
        {"research_openai_model": None},
    ],
)
def test_research_unavailable_when_not_configured(
    client, openai_fixture, configuration
):
    requests = openai_fixture([])
    settings = client.app.dependency_overrides[get_research_settings]()
    client.app.dependency_overrides[get_research_settings] = (
        lambda: settings.model_copy(update=configuration)
    )

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert result.json()["kind"] == "research_unavailable"
    assert not requests


@pytest.mark.parametrize(
    "updates",
    [
        {"instructions": "  "},
        {"input": "x" * 16001},
        {"model": "caller-selected-model"},
        {"output_schema": {"type": "object", "$ref": "https://example.org/remote"}},
        {"output_schema": {**TASK["output_schema"], "additionalProperties": True}},
        {"output_schema": {**TASK["output_schema"], "required": []}},
        {"output_schema": {**TASK["output_schema"], "description": "x" * 16384}},
    ],
)
def test_unsupported_request_rejected_without_provider_call(
    client, openai_fixture, updates
):
    requests = openai_fixture([])

    result = client.post("/api/v1/research", json={**TASK, **updates})

    assert result.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert result.json()["kind"] == "request_validation"
    assert not requests


def test_wall_timeout_cancels_provider(client, monkeypatch):
    cancelled = False

    async def stalled_provider(body, settings):
        nonlocal cancelled
        try:
            await asyncio.sleep(10)
        finally:
            cancelled = True

    client.app.dependency_overrides[http.get_research_provider] = (
        lambda: stalled_provider
    )
    monkeypatch.setattr(http, "RESEARCH_DEADLINE_SECONDS", 0.02)

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.GATEWAY_TIMEOUT
    assert result.json()["kind"] == "research_timeout"
    assert cancelled


def test_unexpected_provider_bug_is_internal_error(client):
    async def broken_provider(body, settings):
        raise RuntimeError("local implementation bug")

    client.app.dependency_overrides[http.get_research_provider] = lambda: broken_provider

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
    assert result.json()["kind"] == "research_failed"
    assert "local implementation bug" not in result.text


def test_response_processing_timeout_is_internal_error(
    client, openai_fixture, monkeypatch
):
    openai_fixture([_search("completed", []), _message({"findings": []}, [])])

    def broken_response(body, result):
        raise TimeoutError("local processing failure")

    monkeypatch.setattr(http, "_build_response", broken_response)
    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
    assert result.json()["kind"] == "research_failed"


def test_research_rejects_excess_hosted_calls(client, openai_fixture):
    searches = [_search("completed", [], f"ws_{index}") for index in range(5)]
    openai_fixture([*searches, _message({"findings": []}, [])])

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.BAD_GATEWAY
    assert result.json()["kind"] == "research_failed"


def test_research_caps_retained_sources(client, openai_fixture):
    urls = [f"https://example.org/{index}" for index in range(105)]
    openai_fixture(
        [
            _search("completed", [{"type": "url", "url": url} for url in urls]),
            _message({"findings": []}, []),
        ]
    )

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.OK
    assert result.json()["sources"] == [{"url": url} for url in urls[:100]]


def test_research_bounds_model_attempts_on_invalid_json(client, openai_fixture):
    message = _message({"findings": []}, [])
    message["content"][0]["text"] = "{"
    requests = openai_fixture([_search("completed", []), message])

    result = client.post("/api/v1/research", json=TASK)

    assert result.status_code == HTTPStatus.BAD_GATEWAY
    assert 1 <= len(requests) <= 2
