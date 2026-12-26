"""Kamal AI - Flask web server.

Run:  python app.py        (or ./run.sh)
Open: http://127.0.0.1:5000

Endpoints:
  GET  /            ChatGPT-like chat page
  GET  /seekha      Page listing everything Kamal has learned (taught/web)
  POST /api/chat    {"message": "..."} -> {"reply": "...", "source": "..."}
  GET  /api/stats   {"total_qa": N, "recent": [...]}
  GET  /api/health  {"status": "ok"}
  GET  /api/history            Chat history, newest first (?limit=&offset=)
  DELETE /api/history/<id>     Delete one history entry
  DELETE /api/history          Delete the whole chat history
  GET  /api/history/export     Download the chat history as a JSON file
  GET  /api/learned            Learned Q&A only (never seed pairs)
  DELETE /api/learned/<id>     Delete one learned Q&A (seed is protected)
"""
import os

from flask import Flask, Response, jsonify, render_template, request

import json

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


@app.route("/seekha")
def learned_page():
    """Page listing everything Kamal has learned (taught / web)."""
    return render_template(
        "learned.html", app_name=APP_NAME, items=memory.get_taught_qa()
    )


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": APP_NAME})


@app.route("/api/history")
def history():
    """Chat history, newest first. ?limit= (default 50, max 200)."""
    try:
        limit = int(request.args.get("limit", 50))
    except ValueError:
        limit = 50
    limit = max(1, min(limit, 200))
    try:
        offset = int(request.args.get("offset", 0))
    except ValueError:
        offset = 0
    offset = max(0, offset)
    return jsonify({"history": memory.get_conversations(limit, offset)})


@app.route("/api/history/export")
def history_export():
    """Download the full chat history as a JSON file."""
    data = memory.get_conversations(limit=10000, offset=0)
    return Response(
        json.dumps({"app": APP_NAME, "history": data}, ensure_ascii=False, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=kamal-ai-chat-history.json"},
    )


@app.route("/api/history/<int:conv_id>", methods=["DELETE"])
def history_delete_one(conv_id):
    if memory.delete_conversation(conv_id):
        return jsonify({"deleted": conv_id})
    return jsonify({"error": "History entry nahi mili."}), 404


@app.route("/api/history", methods=["DELETE"])
def history_delete_all():
    removed = memory.clear_conversations()
    return jsonify({"deleted": removed})


@app.route("/api/learned")
def learned():
    """Learned Q&A only — seed pairs are never listed here."""
    return jsonify({"learned": memory.get_taught_qa()})


@app.route("/api/learned/<int:qa_id>", methods=["DELETE"])
def learned_delete_one(qa_id):
    if memory.delete_qa(qa_id):
        return jsonify({"deleted": qa_id})
    return (
        jsonify(
            {"error": "Ye item delete nahi ho sakta — seed jawab protected hai."}
        ),
        404,
    )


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
