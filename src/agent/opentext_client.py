import os
import re
from datetime import UTC, datetime
from html import unescape
from typing import Any

import requests
from dotenv import load_dotenv

SEARCH_URL = "https://my.opentext.com/api/web/support/search-results"


class SessionCookieExpiredError(RuntimeError):
    """Raised when OpenText rejects the configured session cookie."""


def _strip_html(value: Any) -> str:
    if value is None:
        return ""
    text = re.sub(r"<[^>]*>", " ", str(value))
    return " ".join(unescape(text).split())


def _iso_date(value: Any) -> str:
    if value is None or value == "":
        return ""
    return datetime.fromtimestamp(
        float(value) / 1000, tz=UTC
    ).date().isoformat()


def search_support(
    text: str, start: int = 1, max_results: int = 5
) -> list[dict[str, Any]]:
    load_dotenv()
    session_cookie = os.getenv("OPENTEXT_SESSION_COOKIE")
    if not session_cookie:
        raise RuntimeError(
            "OPENTEXT_SESSION_COOKIE is not set; add it to .env before searching."
        )

    response = requests.get(
        SEARCH_URL,
        params={"text": text, "start": start, "maxResults": max_results},
        headers={"Cookie": session_cookie, "Accept": "application/json"},
        timeout=10,
    )
    if response.status_code == 401:
        raise SessionCookieExpiredError(
            "The OpenText session cookie has expired; update "
            "OPENTEXT_SESSION_COOKIE in .env and try again."
        )
    response.raise_for_status()

    payload = response.json()
    results = payload if isinstance(payload, list) else payload.get("results", [])
    records = []
    for item in results:
        field_map = item.get("fieldMap") or {}
        records.append({
            "title": item.get("title", ""),
            "url": item.get("externalUrl", ""),
            "summary": _strip_html(item.get("summary", "")),
            "product": field_map.get("product", ""),
            "document_type": field_map.get("documentType", ""),
            "source": item.get("source", ""),
            "date": _iso_date(item.get("date")),
        })
    return records
