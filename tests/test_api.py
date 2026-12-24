import json
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app import main  # noqa: E402

api = TestClient(main.app)


def test_health_check():
    assert api.get("/").json() == {"status": "ok"}


def test_chat_streams_the_sources_first_then_the_answer(monkeypatch):
    chunks = [SimpleNamespace(text="Siapkan "), SimpleNamespace(text=None), SimpleNamespace(text="KTP.")]
    asked = {}

    def generate_answer(query, history):
        asked.update(query=query, history=history)
        return iter(chunks), {"retrieved_docs": ["doc"]}

    monkeypatch.setattr(main, "get_rag", lambda: SimpleNamespace(generate_answer=generate_answer))
    turn = {"question": "Halo", "answer": "Hai"}
    response = api.post("/chat", json={"query": "Apa syaratnya?", "history": [turn]})

    assert [json.loads(line) for line in response.text.splitlines()] == [
        {"type": "debug", "data": {"retrieved_docs": ["doc"]}},
        {"type": "chunk", "content": "Siapkan "},
        {"type": "chunk", "content": "KTP."},
    ]
    assert asked == {"query": "Apa syaratnya?", "history": [turn]}


def test_errors_do_not_leak_internal_details(monkeypatch):
    def broken():
        raise RuntimeError("project secret-project-id not found")

    monkeypatch.setattr(main, "get_rag", broken)
    response = api.post("/chat", json={"query": "Halo"})
    assert "error" in response.json()
    assert "secret-project-id" not in response.text
