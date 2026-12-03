from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from agent.opentext_client import (
    SEARCH_URL,
    SessionCookieExpiredError,
    search_support,
)


def test_search_sends_max_results_and_cookie_header(monkeypatch):
    cookie = "test-session-cookie"
    monkeypatch.setenv("OPENTEXT_SESSION_COOKIE", cookie)
    response = Mock(status_code=200)
    response.json.return_value = {"results": []}
    get = Mock(return_value=response)
    monkeypatch.setattr("agent.opentext_client.requests.get", get)

    search_support("fortify", start=2, max_results=3)

    get.assert_called_once_with(
        SEARCH_URL,
        params={"text": "fortify", "start": 2, "maxResults": 3},
        headers={"Cookie": cookie, "Accept": "application/json"},
        timeout=10,
    )


def test_search_maps_fields_strips_summary_and_formats_date(monkeypatch):
    monkeypatch.setenv("OPENTEXT_SESSION_COOKIE", "test-session-cookie")
    response = Mock(status_code=200)
    response.json.return_value = {
        "results": [
            {
                "title": "Fortify article",
                "externalUrl": "https://example.test/article",
                "summary": "<p>Fix &amp; verify</p>",
                "fieldMap": {
                    "product": "Fortify",
                    "documentType": "Knowledge",
                },
                "source": "Support",
                "date": int(
                    datetime(2026, 11, 30, tzinfo=UTC).timestamp() * 1000
                ),
            }
        ]
    }
    monkeypatch.setattr(
        "agent.opentext_client.requests.get", Mock(return_value=response)
    )

    results = search_support("fortify")

    assert results == [
        {
            "title": "Fortify article",
            "url": "https://example.test/article",
            "summary": "Fix & verify",
            "product": "Fortify",
            "document_type": "Knowledge",
            "source": "Support",
            "date": "2026-11-30",
        }
    ]


def test_unauthorized_response_raises_expired_cookie_error(monkeypatch):
    monkeypatch.setenv("OPENTEXT_SESSION_COOKIE", "test-session-cookie")
    monkeypatch.setattr(
        "agent.opentext_client.requests.get", Mock(return_value=Mock(status_code=401))
    )

    with pytest.raises(SessionCookieExpiredError, match="session cookie has expired"):
        search_support("fortify")


def test_missing_session_cookie_raises_clear_error(monkeypatch):
    monkeypatch.setenv("OPENTEXT_SESSION_COOKIE", "")
    get = Mock()
    monkeypatch.setattr("agent.opentext_client.requests.get", get)

    with pytest.raises(RuntimeError, match="OPENTEXT_SESSION_COOKIE is not set"):
        search_support("fortify")

    get.assert_not_called()
