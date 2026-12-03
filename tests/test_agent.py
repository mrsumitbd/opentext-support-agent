import json
from types import SimpleNamespace
from unittest.mock import Mock

from agent.agent import (
    _citation_results,
    _normalize_citation_markers,
    answer,
)
from agent.evaluation import citation_valid, is_refused


def test_normalize_citation_markers_with_line_ranges():
    assert _normalize_citation_markers("See guide【4†L0-L2】.") == "See guide[4]."


def test_refusal_detection_normalizes_curly_apostrophe():
    assert is_refused("I couldn’t find it in OpenText support.")


def test_answerable_non_refusal_requires_at_least_one_citation():
    assert not citation_valid("answerable", False, [], [])
    assert citation_valid(
        "answerable",
        False,
        [{"n": 1, "url": "https://support.test/guide", "title": "Guide"}],
        [],
    )


def test_citation_results_recognizes_adjacent_numbered_citations():
    sources = [
        {"url": "https://support.test/one", "title": "One"},
        {"url": "https://support.test/two", "title": "Two"},
        {"url": "https://support.test/three", "title": "Three"},
        {"url": "https://support.test/four", "title": "Four"},
    ]

    cited, unretrieved = _citation_results("See guides[4] and [1][2].", sources)

    assert cited == [
        {"n": 1, "url": "https://support.test/one", "title": "One"},
        {"n": 2, "url": "https://support.test/two", "title": "Two"},
        {"n": 4, "url": "https://support.test/four", "title": "Four"},
    ]
    assert unretrieved == []


def _tool_response(arguments):
    call = SimpleNamespace(
        id="call-1",
        function=SimpleNamespace(
            name="search_support",
            arguments=json.dumps(arguments),
        ),
        model_dump=lambda exclude_none: {
            "id": "call-1",
            "type": "function",
            "function": {
                "name": "search_support",
                "arguments": json.dumps(arguments),
            },
        },
    )
    message = SimpleNamespace(content=None, tool_calls=[call])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def _final_response(text):
    message = SimpleNamespace(content=text, tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_answer_defaults_optional_result_count_and_tracks_citations(monkeypatch):
    monkeypatch.setenv("TOGETHER_API_KEY", "test-api-key")
    client = Mock()
    client.chat.completions.create.side_effect = [
        _tool_response({"text": "Fortify Eclipse"}),
        _final_response("See the Eclipse plugin guide [1]."),
    ]
    monkeypatch.setattr("agent.agent.OpenAI", Mock(return_value=client))
    search = Mock(
        return_value=[
            {
                "title": "Eclipse plugin guide",
                "summary": "Details are in the guide.",
                "url": "https://support.test/eclipse",
            }
        ]
    )
    monkeypatch.setattr("agent.agent.search_support", search)

    result = answer("How do I set it up?")

    search.assert_called_once_with(text="Fortify Eclipse", max_results=5)
    assert result == {
        "answer": "See the Eclipse plugin guide [1].",
        "retrieved_sources": ["https://support.test/eclipse"],
        "retrieved": [
            {
                "n": 1,
                "title": "Eclipse plugin guide",
                "summary": "Details are in the guide.",
            }
        ],
        "cited_sources": [
            {
                "n": 1,
                "url": "https://support.test/eclipse",
                "title": "Eclipse plugin guide",
            }
        ],
        "unretrieved_citations": [],
        "tool_calls": 1,
    }


def test_answer_caps_result_count_and_flags_unretrieved_citation(monkeypatch):
    monkeypatch.setenv("TOGETHER_API_KEY", "test-api-key")
    client = Mock()
    client.chat.completions.create.side_effect = [
        _tool_response({"text": "Fortify", "max_results": 25}),
        _final_response("See [2] or https://outside.test/article."),
    ]
    monkeypatch.setattr("agent.agent.OpenAI", Mock(return_value=client))
    search = Mock(
        return_value=[
            {
                "title": "Fortify guide",
                "summary": "Guide summary.",
                "url": "https://support.test/fortify",
            }
        ]
    )
    monkeypatch.setattr("agent.agent.search_support", search)

    result = answer("Question")

    search.assert_called_once_with(text="Fortify", max_results=10)
    assert result["retrieved_sources"] == ["https://support.test/fortify"]
    assert result["cited_sources"] == []
    assert result["unretrieved_citations"] == [
        "[2]",
        "https://outside.test/article",
    ]
