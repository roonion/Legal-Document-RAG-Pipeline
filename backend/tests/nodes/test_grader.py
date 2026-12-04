"""CRAG grader node tests."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.config import get_settings
from app.rag.nodes.grader import grade_documents


@pytest.fixture(autouse=True)
def _use_non_groq_provider(monkeypatch: pytest.MonkeyPatch):
    """Use a non-Groq provider so the node takes the LLM path (not the low-quota shortcut)."""
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_grader_rewrite_when_all_incorrect() -> None:
    with patch("app.rag.nodes.grader.get_chat_llm") as m:
        llm = MagicMock()
        llm.ainvoke = AsyncMock(
            return_value=MagicMock(
                content='{"grades":["Incorrect","Incorrect"]}',
            ),
        )
        m.return_value = llm
        out = await grade_documents(
            {
                "messages": [],
                "query": "q",
                "retrieved": [{"text": "a"}, {"text": "b"}],
            },
        )
        assert out["crag_action"] == "rewrite"


@pytest.mark.asyncio
async def test_grader_generate_when_any_not_incorrect() -> None:
    with patch("app.rag.nodes.grader.get_chat_llm") as m:
        llm = MagicMock()
        llm.ainvoke = AsyncMock(
            return_value=MagicMock(
                content='{"grades":["Correct","Incorrect"]}',
            ),
        )
        m.return_value = llm
        out = await grade_documents(
            {
                "messages": [],
                "query": "q",
                "retrieved": [{"text": "a"}, {"text": "b"}],
            },
        )
        assert out["crag_action"] == "generate"
