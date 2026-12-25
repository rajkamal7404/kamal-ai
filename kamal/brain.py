"""Kamal's brain: matching, learning and answering.

How it works (honest, small-scale "learning"):
1. If the message is a teach command, store it (see teacher.py).
2. Look for an exact stored question.
3. Otherwise score every stored question with a TF-IDF-like
   cosine similarity over tokens and use the best one above
   the threshold in config.py.
4. Otherwise try the internet (Wikipedia / DuckDuckGo, no API key).
5. Otherwise reply with the exact Hindi fallback from config.py.

It does NOT claim to understand like a human, and it does NOT
invent an answer when it does not know one.
"""
import math
import re
from collections import Counter

from . import memory, websearch
from .config import FALLBACK_MESSAGE, SIMILARITY_THRESHOLD
from .teacher import parse_teach, teach_message


def _tokens(text):
    text = memory.normalise(text)
    return [t for t in text.split() if len(t) > 1]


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
    """Return (answer, score, source) for the best stored pair, or None."""
    q_tokens = _tokens(question)
    if not q_tokens:
        return None
    doc_tokens = [_tokens(p["question"]) for p in pairs]
    idf = _idf(doc_tokens)
    q_vec = _tfidf_vector(q_tokens, idf)
    best = None
    best_score = 0.0
    for pair, tokens in zip(pairs, doc_tokens):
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
    'web', 'fallback'.
    """
    if not question or not question.strip():
        return {"reply": FALLBACK_MESSAGE, "source": "fallback"}

    question = question.strip()

    # 1. Teaching comes first.
    taught = parse_teach(question)
    if taught:
        q, a = taught
        memory.add_qa(q, a, source="taught", db_path=db_path)
        memory.add_conversation(question, teach_message(q, a), db_path=db_path)
        return {"reply": teach_message(q, a), "source": "taught"}

    pairs = memory.get_all_qa(db_path=db_path)

    # 2. Exact match (fast path).
    norm = memory.normalise(question)
    for pair in pairs:
        if pair["norm_question"] == norm:
            memory.add_conversation(question, pair["answer"], db_path=db_path)
            return {"reply": pair["answer"], "source": "memory"}

    # 3. TF-IDF-like similarity match.
    matched = best_match(question, pairs)
    if matched:
        answer, _score, _src = matched
        memory.add_conversation(question, answer, db_path=db_path)
        return {"reply": answer, "source": "memory"}

    # 4. Internet search (no API key). Only for longer, factual questions.
    if allow_web and len(_tokens(question)) >= 2:
        result = websearch.search(question)
        if result:
            reply = f"Internet se mila ({result['source']}): {result['text']}"
            memory.add_conversation(question, reply, db_path=db_path)
            return {"reply": reply, "source": result["source"]}

    # 5. Honest fallback - never invent an answer.
    memory.add_conversation(question, FALLBACK_MESSAGE, db_path=db_path)
    return {"reply": FALLBACK_MESSAGE, "source": "fallback"}
