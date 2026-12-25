"""Kamal's brain: matching, learning and answering.

How it works (honest, small-scale "learning"):
1. If the message is a teach command, store it (see teacher.py).
   Seed answers cannot be overwritten by teaching.
2. Look for an exact stored question (also in canonical form, so
   Devanagari "पायथन क्या है" matches Roman "python kya hai").
3. Otherwise score every stored question with a TF-IDF-like
   cosine similarity - but ONLY when every content word of the
   question also appears in the stored question. A single common
   word (e.g. "python" in "python ka creator kaun hai") is never
   enough to return an old answer.
4. Otherwise try the internet (Wikipedia / DuckDuckGo, no API key),
   even for a single content word, and SAVE a web answer so Kamal
   remembers it next time.
5. Otherwise reply with the exact Hindi fallback from config.py.

It does NOT claim to understand like a human, and it does NOT
invent an answer when it does not know one.
"""
import math
import re
from collections import Counter

from . import memory, websearch
from .config import (
    DEVANAGARI_MAP,
    DEVANAGARI_STOPWORDS,
    FALLBACK_MESSAGE,
    SEED_PROTECTED_MESSAGE,
    SIMILARITY_THRESHOLD,
    STOPWORDS,
)
from .teacher import parse_teach, teach_message


def _tokens(text):
    """Content tokens of a question: stopwords removed, Devanagari
    words mapped to the Roman words used in the seed data.

    Examples: "varanasi kahan hai" -> ["varanasi"],
    "taj mahal kahan hai" -> ["taj", "mahal"],
    "पायथन क्या है" -> ["python"].
    """
    tokens = []
    for token in memory.normalise(text).split():
        if token in DEVANAGARI_STOPWORDS:
            continue
        mapped = DEVANAGARI_MAP.get(token, token)
        for part in mapped.split():
            if part and len(part) > 1 and part not in STOPWORDS:
                tokens.append(part)
    return tokens


def _idf(doc_tokens):
    """Inverse document frequency over the stored questions."""
    n = max(len(doc_tokens), 1)
    df = Counter()
    for tokens in doc_tokens:
        for token in set(tokens):
            df[token] += 1
    return {t: math.log((n + 1) / (c + 1)) + 1.0 for t, c in df.items()}


def _tfidf_vector(tokens, idf):
    counts = Counter(tokens)
    total = max(len(tokens), 1)
    return {t: (c / total) * idf.get(t, 1.0) for t, c in counts.items()}


def _cosine(vec_a, vec_b):
    dot = sum(v * vec_b.get(k, 0.0) for k, v in vec_a.items())
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def best_match(question, pairs):
    """Return (answer, score, source) for the best stored pair, or None.

    Strict rule: every content word of the question must appear in
    the stored question. That is why "python ka creator kaun hai"
    (content words: python, creator) does NOT match "python kya hai"
    (content words: python), while "python kya hota hai" (content
    words: python - "hota" is a stopword) DOES match it.
    """
    q_tokens = _tokens(question)
    if not q_tokens:
        return None
    q_set = set(q_tokens)
    doc_tokens = [_tokens(p["question"]) for p in pairs]
    idf = _idf(doc_tokens)
    q_vec = _tfidf_vector(q_tokens, idf)
    best = None
    best_score = 0.0
    for pair, tokens in zip(pairs, doc_tokens):
        doc_set = set(tokens)
        if not doc_set:
            continue
        # Token coverage: all question content words must be covered.
        if not q_set.issubset(doc_set):
            continue
        score = _cosine(q_vec, _tfidf_vector(tokens, idf))
        if score > best_score:
            best_score = score
            best = pair
    if best and best_score >= SIMILARITY_THRESHOLD:
        return best["answer"], best_score, best["source"]
    return None


def ask(question, db_path=None, allow_web=True):
    """Answer a question. Returns a dict with keys: reply, source.

    source is one of: 'taught' (just learned), 'memory', 'wikipedia',
    'web', 'fallback', 'protected' (tried to change a seed answer).
    """
    if not question or not question.strip():
        return {"reply": FALLBACK_MESSAGE, "source": "fallback"}

    question = question.strip()

    # 1. Teaching comes first - but seed answers are protected.
    taught = parse_teach(question)
    if taught:
        q, a = taught
        saved = memory.add_qa(q, a, source="taught", db_path=db_path)
        if not saved:
            memory.add_conversation(question, SEED_PROTECTED_MESSAGE, db_path=db_path)
            return {"reply": SEED_PROTECTED_MESSAGE, "source": "protected"}
        memory.add_conversation(question, teach_message(q, a), db_path=db_path)
        return {"reply": teach_message(q, a), "source": "taught"}

    pairs = memory.get_all_qa(db_path=db_path)

    # 2. Exact match (fast path), also in canonical content-token form
    # so Devanagari questions match Roman seed questions.
    norm = memory.normalise(question)
    q_tokens_set = set(_tokens(question))
    for pair in pairs:
        if pair["norm_question"] == norm:
            memory.add_conversation(question, pair["answer"], db_path=db_path)
            return {"reply": pair["answer"], "source": "memory"}
        if q_tokens_set and q_tokens_set == set(_tokens(pair["question"])):
            memory.add_conversation(question, pair["answer"], db_path=db_path)
            return {"reply": pair["answer"], "source": "memory"}

    # 3. Strict TF-IDF-like similarity match.
    matched = best_match(question, pairs)
    if matched:
        answer, _score, _src = matched
        memory.add_conversation(question, answer, db_path=db_path)
        return {"reply": answer, "source": "memory"}

    # 4. Internet search (no API key). Even a single content word
    # is enough - e.g. "varanasi kahan hai" leaves only "varanasi".
    if allow_web and _tokens(question):
        result = websearch.search(question)
        if result:
            reply = f"Internet se mila ({result['source']}): {result['text']}"
            # Remember the web answer so next time it comes from memory.
            memory.add_qa(question, result["text"], source=result["source"], db_path=db_path)
            memory.add_conversation(question, reply, db_path=db_path)
            return {"reply": reply, "source": result["source"]}

    # 5. Honest fallback - never invent an answer.
    memory.add_conversation(question, FALLBACK_MESSAGE, db_path=db_path)
    return {"reply": FALLBACK_MESSAGE, "source": "fallback"}
