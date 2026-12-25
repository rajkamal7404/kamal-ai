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
input.focus();
