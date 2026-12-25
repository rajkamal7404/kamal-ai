"""Kamal AI - Flask web server.

Run:  python app.py        (or ./run.sh)
Open: http://127.0.0.1:5000

Endpoints:
  GET  /            ChatGPT-like chat page
  POST /api/chat    {"message": "..."} -> {"reply": "...", "source": "..."}
  GET  /api/stats   {"total_qa": N, "recent": [...]}
  GET  /api/health  {"status": "ok"}
"""
import os

from flask import Flask, jsonify, render_template, request

from kamal import memory
from kamal.brain import ask
from kamal.config import APP_NAME, MAX_MESSAGE_LENGTH

# Debug only when explicitly enabled, e.g. KAMAL_DEBUG=1 python app.py.
# Default is False - never run with the debugger on in production.
DEBUG = os.environ.get("KAMAL_DEBUG", "").strip().lower() in ("1", "true", "yes")

app = Flask(__name__)
memory.init_db()


@app.route("/")
def index():
    return render_template("index.html", app_name=APP_NAME)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": APP_NAME})


@app.route("/api/stats")
def stats():
    return jsonify(
        {
            "total_qa": memory.count_qa(),
            "recent": memory.get_recent_conversations(limit=10),
        }
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message khaali hai. Kuch likhiye."}), 400
    if len(message) > MAX_MESSAGE_LENGTH:
        return (
            jsonify(
                {
                    "error": (
                        f"Message bahut lamba hai. Maximum {MAX_MESSAGE_LENGTH} "
                        "characters allowed hai. Chhota message likhiye."
                    )
                }
            ),
            400,
        )
    result = ask(message)
    return jsonify({"reply": result["reply"], "source": result["source"]})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=DEBUG)
