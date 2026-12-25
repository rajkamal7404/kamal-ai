"""Internet search for Kamal AI - no API key needed.

Strategy (in order):
1. Extract the topic from the question (stopwords removed), e.g.
   "taj mahal kahan hai" -> "taj mahal", "varanasi kahan hai" -> "varanasi".
   The whole question is never used as a Wikipedia title.
2. English Wikipedia: first try the topic as a page title, then the
   Wikipedia search API to find the right page.
3. Hindi Wikipedia (hi.wikipedia.org): same two steps.
4. DuckDuckGo HTML search (free, no key) with the topic.

All calls are wrapped in short timeouts. If there is no internet, or
nothing useful comes back, search() returns None and the caller
uses the honest Hindi fallback instead of inventing an answer.
"""
import json
import re
import urllib.parse
import urllib.request

from .config import (
    DEVANAGARI_MAP,
    DEVANAGARI_STOPWORDS,
    STOPWORDS,
    WEB_TIMEOUT_SECONDS,
)
from .memory import normalise

HEADERS = {"User-Agent": "KamalAI/0.1 (learning project; +https://kamaldnp.com)"}


def extract_topic(question):
    """Return the search topic: content words of the question only.

    Stopwords (Roman, English and Devanagari) are removed and common
    Devanagari words are mapped to the Roman words used in the seeds,
    e.g. "taj mahal kahan hai" -> "taj mahal",
    "varanasi kahan hai" -> "varanasi", "पायथन क्या है" -> "python".
    Returns "" when nothing is left.
    """
    if not question:
        return ""
    words = []
    for token in normalise(question).split():
        if token in DEVANAGARI_STOPWORDS:
            continue
        mapped = DEVANAGARI_MAP.get(token, token)
        for part in mapped.split():
            if part and part not in STOPWORDS:
                words.append(part)
    return " ".join(words)


def _get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_SECONDS) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


def _get_text(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_SECONDS) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def wikipedia_summary(query, lang="en"):
    """Return a short Wikipedia summary for a page title, or None."""
    try:
        title = urllib.parse.quote(query.strip())
        data = _get_json(
            f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"
        )
        summary = data.get("extract")
        if summary and len(summary) > 40:
            return summary.strip()
    except Exception:
        return None
    return None


def wikipedia_search(query, lang="en"):
    """Use Wikipedia's search API, then fetch the top page's summary.

    Returns a summary string, or None.
    """
    try:
        q = urllib.parse.urlencode(
            {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json",
                "srlimit": 1,
            }
        )
        data = _get_json(f"https://{lang}.wikipedia.org/w/api.php?{q}")
        results = data.get("query", {}).get("search", [])
        if not results:
            return None
        title = results[0].get("title")
        if not title:
            return None
        return wikipedia_summary(title, lang=lang)
    except Exception:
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
    topic = extract_topic(query) or query.strip()
    try:
        # 1. English Wikipedia: topic as title, then search API.
        wiki = wikipedia_summary(topic, lang="en")
        if wiki:
            return {"text": wiki, "source": "wikipedia"}
        wiki = wikipedia_search(topic, lang="en")
        if wiki:
            return {"text": wiki, "source": "wikipedia"}
        # 2. Hindi Wikipedia: same two steps.
        wiki = wikipedia_summary(topic, lang="hi")
        if wiki:
            return {"text": wiki, "source": "wikipedia"}
        wiki = wikipedia_search(topic, lang="hi")
        if wiki:
            return {"text": wiki, "source": "wikipedia"}
        # 3. DuckDuckGo with the topic (not the whole question).
        web = duckduckgo_search(topic)
        if web:
            return {"text": web, "source": "web"}
    except Exception:
        return None
    return None
