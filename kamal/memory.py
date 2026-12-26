"""SQLite storage for Kamal AI.

Tables:
- qa_pairs: question, normalised question, answer, source, created_at
- conversations: user message, Kamal reply, created_at

The database file lives in data/kamal.db and is NOT committed to git.
"""
import sqlite3
from pathlib import Path

from .config import DB_PATH
from .seed_data import SEED_QA


def _connect(db_path=None):
    path = Path(db_path) if db_path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    """Create tables and seed starter Q&A.

    Seed Q&A are inserted with INSERT OR IGNORE on EVERY start, not
    only when the table is empty. That way new questions added later
    to seed_data.py reach an existing database, while a question the
    user already taught (same norm_question) is never overwritten.
    """
    conn = _connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS qa_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                norm_question TEXT NOT NULL UNIQUE,
                answer TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'seed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                reply TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        for question, answer in SEED_QA:
            conn.execute(
                "INSERT OR IGNORE INTO qa_pairs "
                "(question, norm_question, answer, source) VALUES (?, ?, ?, 'seed')",
                (question, normalise(question), answer),
            )
        conn.commit()
    finally:
        conn.close()


def normalise(text):
    """Lower-case, strip punctuation and extra spaces for matching."""
    import re

    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\u0900-\u097f ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def add_qa(question, answer, source="taught", db_path=None):
    """Store (or update) a question-answer pair. Returns True on success.

    A pair whose source is 'seed' is protected: it is NEVER
    overwritten by a 'taught' / 'wikipedia' / 'web' answer. Only a
    previously taught pair (source 'taught') may be updated by
    teaching it again. Returns False when a seed pair was protected.
    """
    question = question.strip()
    answer = answer.strip()
    if not question or not answer:
        return False
    conn = _connect(db_path)
    try:
        existing = conn.execute(
            "SELECT source FROM qa_pairs WHERE norm_question = ?",
            (normalise(question),),
        ).fetchone()
        if existing and existing["source"] == "seed" and source != "seed":
            # Seed answers are the trusted starter knowledge.
            return False
        conn.execute(
            "INSERT INTO qa_pairs (question, norm_question, answer, source) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(norm_question) DO UPDATE SET "
            "answer=excluded.answer, source=excluded.source, question=excluded.question",
            (question, normalise(question), answer, source),
        )
        conn.commit()
        return True
    finally:
        conn.close()


def get_all_qa(db_path=None):
    """Return all stored Q&A pairs as a list of dicts."""
    conn = _connect(db_path)
    try:
        rows = conn.execute(
            "SELECT id, question, norm_question, answer, source "
            "FROM qa_pairs ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_taught_qa(db_path=None):
    """Return only the Q&A Kamal learned after seeding (taught / web).

    Seed pairs are the trusted starter knowledge and are never listed
    here, so they can never be deleted from the learned-items page.
    """
    conn = _connect(db_path)
    try:
        rows = conn.execute(
            "SELECT id, question, answer, source, created_at FROM qa_pairs "
            "WHERE source != 'seed' ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def delete_qa(qa_id, db_path=None):
    """Delete one learned Q&A pair by id. Returns True if deleted.

    Seed pairs are protected and are never deleted: returns False
    when the id belongs to a seed pair (or does not exist).
    """
    conn = _connect(db_path)
    try:
        row = conn.execute(
            "SELECT source FROM qa_pairs WHERE id = ?", (qa_id,)
        ).fetchone()
        if not row or row["source"] == "seed":
            return False
        conn.execute("DELETE FROM qa_pairs WHERE id = ?", (qa_id,))
        conn.commit()
        return True
    finally:
        conn.close()


def count_qa(db_path=None):
    conn = _connect(db_path)
    try:
        return conn.execute("SELECT COUNT(*) AS c FROM qa_pairs").fetchone()["c"]
    finally:
        conn.close()


def add_conversation(user_message, reply, db_path=None):
    conn = _connect(db_path)
    try:
        conn.execute(
            "INSERT INTO conversations (user_message, reply) VALUES (?, ?)",
            (user_message, reply),
        )
        conn.commit()
    finally:
        conn.close()


def get_recent_conversations(limit=20, db_path=None):
    conn = _connect(db_path)
    try:
        rows = conn.execute(
            "SELECT user_message, reply FROM conversations "
            "ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in reversed(rows)]
    finally:
        conn.close()


def get_conversations(limit=50, offset=0, db_path=None):
    """Chat history, newest first, with ids for viewing/deleting."""
    conn = _connect(db_path)
    try:
        rows = conn.execute(
            "SELECT id, user_message, reply, created_at FROM conversations "
            "ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def delete_conversation(conv_id, db_path=None):
    """Delete one chat-history entry by id. Returns True if deleted."""
    conn = _connect(db_path)
    try:
        cur = conn.execute(
            "DELETE FROM conversations WHERE id = ?", (conv_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def clear_conversations(db_path=None):
    """Delete the whole chat history. Returns how many rows were removed."""
    conn = _connect(db_path)
    try:
        cur = conn.execute("DELETE FROM conversations")
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
