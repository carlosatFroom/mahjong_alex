import base64
import os
import sys
from unittest.mock import MagicMock

import pytest
import requests
from fastapi.testclient import TestClient

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

import main  # noqa: E402

# 1x1 transparent PNG
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)


def _ok_response(payload):
    resp = MagicMock()
    resp.json.return_value = payload
    resp.raise_for_status.return_value = None
    return resp


@pytest.fixture
def client(monkeypatch):
    # index.html is read relative to the working directory
    monkeypatch.chdir(REPO_ROOT)
    return TestClient(main.app)


def test_root_serves_html(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/html")
    assert "<html" in resp.text.lower()


def test_health_when_ollama_up(client, monkeypatch):
    payload = {"models": [{"name": main.OLLAMA_MODEL}]}
    mock_get = MagicMock(return_value=_ok_response(payload))
    monkeypatch.setattr(main.requests, "get", mock_get)

    resp = client.get("/api/health")

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["available_models"] == 1
    mock_get.assert_called_once()


def test_chat_with_image_returns_model_reply(client, monkeypatch):
    payload = {
        "message": {"role": "assistant", "content": "Discard the 9 bamboo."},
        "model": main.OLLAMA_MODEL,
        "prompt_eval_count": 10,
        "eval_count": 5,
    }
    mock_post = MagicMock(return_value=_ok_response(payload))
    monkeypatch.setattr(main.requests, "post", mock_post)

    resp = client.post(
        "/api/chat",
        data={"message": "What should I discard?"},
        files={"image": ("hand.png", PNG_BYTES, "image/png")},
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["response"] == "Discard the 9 bamboo."
    assert body["model"] == main.OLLAMA_MODEL
    assert body["has_image"] is True
    sent = mock_post.call_args.kwargs["json"]
    assert sent["messages"][-1]["images"] == [base64.b64encode(PNG_BYTES).decode()]


def test_chat_returns_error_when_ollama_unreachable(client, monkeypatch):
    mock_post = MagicMock(side_effect=requests.ConnectionError("down"))
    monkeypatch.setattr(main.requests, "post", mock_post)

    resp = client.post("/api/chat", data={"message": "hi"})

    assert resp.status_code >= 500
    assert "detail" in resp.json()
    mock_post.assert_called_once()
