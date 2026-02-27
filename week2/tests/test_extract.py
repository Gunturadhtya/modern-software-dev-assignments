import os
import pytest

from ..app.services.extract import extract_action_items, extract_action_items_llm


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()

    items = extract_action_items(text)
    assert "Set up database" in items
    assert "implement API extract endpoint" in items
    assert "Write tests" in items


def make_dummy_response(content: str):
    # helper that mimics the object returned by ollama.chat
    class Dummy:
        def __init__(self, c):
            self.message = type("o", (), {"content": c})

    return Dummy(content)


def test_extract_llm_success(monkeypatch):
    # a simple bullet list that the LLM should return as a JSON array
    text = """
    - First task
    - Second task
    """.strip()

    # patch the chat call to return a clean JSON string
    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response('["First task", "Second task"]'),
    )

    items = extract_action_items_llm(text)
    assert items == ["First task", "Second task"]


def test_extract_llm_with_noise(monkeypatch):
    # model returns some extra text around the JSON array
    text = "todo: clean up code"
    noisy = "Here you go:\n[\"clean up code\"]\nThank you!"
    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response(noisy),
    )

    items = extract_action_items_llm(text)
    assert items == ["clean up code"]


def test_extract_llm_empty(monkeypatch):
    # empty input should short-circuit without calling chat
    called = False

    def fake_chat(*args, **kwargs):
        nonlocal called
        called = True
        return make_dummy_response("[]")

    monkeypatch.setattr("week2.app.services.extract.chat", fake_chat)
    items = extract_action_items_llm("")
    assert items == []
    assert not called


def test_extract_llm_fallback_to_heuristic(monkeypatch):
    # If the model returns an empty array, we should fall back to the
    # heuristic extractor which will still pick up bullet items.
    text = """
    - [ ] Hello
    - [ ] todo: hahahah
    """.strip()

    monkeypatch.setattr(
        "week2.app.services.extract.chat",
        lambda *args, **kwargs: make_dummy_response('[]'),
    )

    items = extract_action_items_llm(text)
    # heuristic fallback should still find two action items
    assert len(items) == 2
    assert any("Hello" in i for i in items)
    assert any("hahahah" in i.lower() for i in items)
