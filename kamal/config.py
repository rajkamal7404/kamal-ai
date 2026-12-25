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
# similarity to the question is at least this high, AND every
# content word of the question appears in the stored question
# (see kamal/brain.py best_match). Raised from 0.25 to 0.50 so a
# single common word (e.g. "python") cannot trigger a wrong answer.
SIMILARITY_THRESHOLD = 0.50

# Web search: seconds before giving up and using the offline fallback.
WEB_TIMEOUT_SECONDS = 5

# /api/chat: maximum message length in characters.
MAX_MESSAGE_LENGTH = 1000

# Exact fallback message, as requested by Raj Kamal (in Hindi).
FALLBACK_MESSAGE = (
    "Sir, abhi main seekh raha hoon, dheere-dheere main aapko jawab dena "
    "shuru kar dunga. Abhi mere paas data kam hai. "
    "Aap mujhe sikha sakte hain - likhiye: "
    "seekho: [sawal] ka jawab [jawab] hai"
)

# Message when someone tries to change a seed answer with "seekho:".
SEED_PROTECTED_MESSAGE = (
    "Sir, ye jawab seed data ka hai, isliye ise 'seekho:' se badla "
    "nahi ja sakta. Seed jawab badalne ke liye seed_data.py mein "
    "badlav karna hoga."
)

APP_NAME = "Kamal AI"
APP_TAGLINE = "Aapka khud ka seekhne wala AI - Your own self-learning AI"

# Words that carry no meaning for matching / search topics.
# Roman Hindi + English question words, copulas and fillers.
STOPWORDS = {
    # Roman Hindi
    "kya", "hai", "hain", "kahan", "kahaan", "kaun", "kaise", "kab",
    "kyun", "kyon", "ka", "ki", "ke", "ko", "mein", "me", "par", "se",
    "aur", "bhi", "hota", "hoti", "hote", "tha", "thi", "the", "ho",
    "raha", "rahi", "rahe", "batao", "bataiye", "batayein", "kijiye",
    "mujhe", "yeh", "ye", "woh", "wo", "is", "us", "kaunsa", "kaunsi",
    "kaisa", "kaisi", "kitna", "kitni", "kahan", "kidhar", "kabhi",
    # English
    "who", "is", "are", "was", "were", "what", "how", "where", "when",
    "why", "which", "the", "a", "an", "in", "of", "to", "do", "does",
    "did", "tell", "please", "can", "you", "your", "about", "for",
    "on", "at", "by", "with", "from", "it", "its", "this", "that",
}

# Devanagari question words / fillers (same role as STOPWORDS).
DEVANAGARI_STOPWORDS = {
    "क्या", "है", "हैं", "कहाँ", "कहां", "कौन", "कैसे", "कब", "क्यों",
    "का", "की", "के", "को", "में", "पर", "से", "और", "भी", "होता",
    "होती", "होते", "था", "थी", "थे", "हो", "रहा", "रही", "रहे",
    "बताओ", "बताइए", "बताइये", "मुझे", "यह", "ये", "वो", "वह",
    "कैसा", "कैसी", "कितना", "कितनी", "किस", "किसका", "किसकी",
}

# Small mapping of common Devanagari words to the Roman words used
# in the seed data, so "पायथन क्या है" matches "python kya hai".
# A value may contain a space (it is split again after mapping).
DEVANAGARI_MAP = {
    "पायथन": "python",
    "भारत": "bharat",
    "राजधानी": "rajdhani",
    "नई": "new",
    "दिल्ली": "delhi",
    "फ्लास्क": "flask",
    "कमल": "kamal",
    "वाराणसी": "varanasi",
    "ताज": "taj",
    "महल": "mahal",
    "प्रधान": "pradhan",
    "मंत्री": "mantri",
    "प्रधानमंत्री": "pradhan mantri",
    "निर्माता": "creator",
    "बनाने": "creator",
    "वाला": "",
    "वाली": "",
    "इंटरनेट": "internet",
    "मशीन": "machine",
    "लर्निंग": "learning",
    "एआई": "ai",
    "वेरिएबल": "variable",
    "लूप": "loop",
    "फंक्शन": "function",
    "लिस्ट": "list",
    "नमस्ते": "namaste",
    "तुम": "tum",
    "कौन": "kaun",
    "हो": "ho",
}
