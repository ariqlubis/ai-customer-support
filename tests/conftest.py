"""Replaces the Google Cloud and Gemini clients, so the tests need no credentials or network."""

import sys
import types
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest


def module(name, **attributes):
    created = types.ModuleType(name)
    created.__dict__.update(attributes)
    return created


sys.modules["app.config"] = module(
    "app.config",
    settings=SimpleNamespace(
        PROJECT_ID="test-project",
        EMBEDDING_MODEL="test-embedding",
        GENERATION_MODEL="test-model",
        TOP_K=3,
    ),
    client=MagicMock(),
)
sys.modules["app.logger"] = module("app.logger", get_logger=MagicMock())
sys.modules["app.embedding"] = module("app.embedding", get_embedding=lambda text: [0.1, 0.2])

bigquery = module("google.cloud.bigquery", Client=MagicMock())
sys.modules["google.cloud.bigquery"] = bigquery
sys.modules["google.cloud"] = module("google.cloud", bigquery=bigquery)
sys.modules["google.genai.types"] = module(
    "google.genai.types", GenerateContentConfig=lambda **options: SimpleNamespace(**options)
)
sys.modules.setdefault("google.genai", module("google.genai"))
sys.modules.setdefault("google", module("google"))


class Row(dict):
    """A BigQuery row: readable as row["question"] and as row.question."""

    __getattr__ = dict.__getitem__


@pytest.fixture
def client():
    from app import rag

    rag.client.reset_mock()
    rag.client.models.generate_content.return_value = SimpleNamespace(text=" pertanyaan mandiri \n")
    return rag.client


@pytest.fixture
def rag_system(client):
    from app.rag import RAGSystem

    system = RAGSystem()
    system.bq_client = MagicMock()
    system.bq_client.query.return_value.result.return_value = [
        Row(category="loan", question="Apa syaratnya?", answer="KTP dan KK.")
    ]
    return system
