"""Configuration for Kamal AI.

Keep everything here in one place so the behaviour can be tuned
without touching the learning logic.
"""
from pathlib import Path

# Project root: kamal-ai/
BASE_DIR = Path(__file__).resolve().parent.parent

# SQLite database (created on first run, never committed to git)
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "kamal.db"

# Matching: a stored answer is used only when its TF-IDF cosine
# similarity to the question is at least this high.
SIMILARITY_THRESHOLD = 0.25

# Web search: seconds before giving up and using the offline fallback.
WEB_TIMEOUT_SECONDS = 5

# Exact fallback message, as requested by Raj Kamal (in Hindi).
FALLBACK_MESSAGE = (
    "Sir, abhi main seekh raha hoon, dheere-dheere main aapko jawab dena "
    "shuru kar dunga. Abhi mere paas data kam hai. "
    "Aap mujhe sikha sakte hain - likhiye: "
    "seekho: [sawal] ka jawab [jawab] hai"
)

APP_NAME = "Kamal AI"
APP_TAGLINE = "Aapka khud ka seekhne wala AI - Your own self-learning AI"
