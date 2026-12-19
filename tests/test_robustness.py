import os
import sys
from unittest.mock import MagicMock

import requests
from fastapi.testclient import TestClient

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

import main  # noqa: E402


def _ok_response(payload):
    response = MagicMock()
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    return response


def test_health_returns_200_when_ollama_is_up(monkeypatch):
    monkeypatch.setattr(
        main.requests,
        "get",
        MagicMock(return_value=_ok_response({"models": []})),
    )

    response = TestClient(main.app).get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_returns_503_when_ollama_is_unreachable(monkeypatch):
    monkeypatch.setattr(
        main.requests,
        "get",
        MagicMock(side_effect=requests.ConnectionError("down")),
    )

    response = TestClient(main.app).get("/api/health")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"


def test_root_works_outside_repository_cwd(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    response = TestClient(main.app).get("/")

    assert response.status_code == 200
    assert "<html" in response.text.lower()


def test_chat_rejects_upload_without_content_type(monkeypatch):
    mock_post = MagicMock()
    monkeypatch.setattr(main.requests, "post", mock_post)

    response = TestClient(main.app).post(
        "/api/chat",
        data={"message": "hi"},
        files={"image": ("hand", b"not an image", None)},
    )

    assert 400 <= response.status_code < 500
    assert "image" in response.json()["detail"].lower()
    mock_post.assert_not_called()
