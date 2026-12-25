"""Internet search for Kamal AI - no API key needed.

Strategy (in order):
1. Wikipedia summary API (free, no key) - best for factual topics.
2. DuckDuckGo HTML search (free, no key) - general web results.

Both are wrapped in short timeouts. If there is no internet, or
nothing useful comes back, search() returns None and the caller
uses the honest Hindi fallback instead of inventing an answer.
"""
import json
import re
import urllib.parse
import urllib.request

from .config import WEB_TIMEOUT_SECONDS

HEADERS = {"User-Agent": "KamalAI/0.1 (learning project; +https://kamaldnp.com)"}


def _get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_SECONDS) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


def _get_text(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_SECONDS) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def wikipedia_summary(query):
    """Return a short Wikipedia summary, or None."""
    try:
        title = urllib.parse.quote(query.strip())
        data = _get_json(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
        )
        summary = data.get("extract")
        if summary and len(summary) > 40:
            return summary.strip()
    except Exception:
        return None
    return None


def duckduckgo_search(query):
    """Return the first useful DuckDuckGo HTML result snippet, or None."""
    try:
        q = urllib.parse.urlencode({"q": query})
        html = _get_text(f"https://html.duckduckgo.com/html/?{q}")
        # Result snippets live in <a class="result__a">...</a> followed
        # by <a class="result__snippet">...</a>
        snippets = re.findall(
            r'class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL
        )
        for snippet in snippets:
            text = re.sub(r"<[^>]+>", "", snippet)
            text = re.sub(r"\s+", " ", text).strip()
            if len(text) > 40:
                return text
    except Exception:
        return None
    return None


def search(query):
    """Search the internet for `query`.

    Returns a dict {"text": ..., "source": "wikipedia"|"web"} or None.
    Never raises - a failed search is a normal outcome (offline etc.).
    """
    if not query or not query.strip():
        return None
    try:
        wiki = wikipedia_summary(query)
        if wiki:
            return {"text": wiki, "source": "wikipedia"}
        web = duckduckgo_search(query)
        if web:
            return {"text": web, "source": "web"}
    except Exception:
        return None
    return None
