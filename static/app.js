// Kamal AI chat frontend - plain JavaScript, no build step.
const messagesEl = document.getElementById("messages");
const form = document.getElementById("chatForm");
const input = document.getElementById("chatInput");
const qaCountEl = document.getElementById("qaCount");

function addMessage(text, who, source) {
  const wrap = document.createElement("div");
  wrap.className = "msg " + who;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = who === "ai" ? "🌸" : "🧑";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  if (source) {
    const src = document.createElement("div");
    src.className = "source";
    src.textContent = "source: " + source;
    bubble.appendChild(src);
  }
  wrap.appendChild(avatar);
  wrap.appendChild(bubble);
  messagesEl.appendChild(wrap);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function refreshStats() {
  try {
    const res = await fetch("/api/stats");
    const data = await res.json();
    if (qaCountEl) qaCountEl.textContent = data.total_qa;
  } catch (e) { /* stats are optional */ }
}

const historyListEl = document.getElementById("historyList");

function showHistoryItem(item) {
  messagesEl.innerHTML = "";
  addMessage(item.user_message, "user");
  addMessage(item.reply, "ai");
}

async function refreshHistory() {
  if (!historyListEl) return;
  try {
    const res = await fetch("/api/history?limit=30");
    const data = await res.json();
    historyListEl.innerHTML = "";
    (data.history || []).forEach((item) => {
      const row = document.createElement("div");
      row.className = "history-item";
      const label = document.createElement("span");
      label.textContent = item.user_message;
      label.title = item.user_message;
      label.addEventListener("click", () => showHistoryItem(item));
      const del = document.createElement("button");
      del.className = "history-del";
      del.textContent = "✕";
      del.title = "Ye chat delete karo";
      del.addEventListener("click", async (e) => {
        e.stopPropagation();
        await fetch("/api/history/" + item.id, { method: "DELETE" });
        refreshHistory();
      });
      row.appendChild(label);
      row.appendChild(del);
      historyListEl.appendChild(row);
    });
    if (!historyListEl.children.length) {
      historyListEl.innerHTML = "<div class='empty-note'>Abhi koi chat history nahi hai.</div>";
    }
  } catch (e) { /* history is optional */ }
}

const clearBtn = document.getElementById("clearHistory");
if (clearBtn) {
  clearBtn.addEventListener("click", async () => {
    if (!confirm("Poori chat history delete kar dun?")) return;
    await fetch("/api/history", { method: "DELETE" });
    refreshHistory();
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  addMessage(text, "user");
  input.value = "";
  addMessage("Kamal soch raha hai…", "ai");
  const thinking = messagesEl.lastElementChild;
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    thinking.remove();
    addMessage(data.reply || data.error || "Kuch gadbad hui.", "ai", data.source);
    refreshStats();
    refreshHistory();
  } catch (err) {
    thinking.remove();
    addMessage("Server se connect nahi ho paya. Kya app.py chal raha hai?", "ai");
  }
});

document.getElementById("newChat").addEventListener("click", () => {
  messagesEl.innerHTML = "";
  addMessage("Namaste! Main Kamal hoon. Naya chat shuru ho gaya hai — kuch poochhiye.", "ai");
});

refreshStats();
refreshHistory();
input.focus();
