const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const box = document.getElementById("messages");
const history = [];

function addMessage(role, text) {
  const el = document.createElement("div");
  el.className = `message ${role}`;
  el.textContent = text;
  box.appendChild(el);
  box.scrollTop = box.scrollHeight;
  return el;
}

async function loadProfile() {
  const response = await fetch("/api/profile");
  const profile = await response.json();
  document.getElementById("name").textContent = profile.name;
  document.getElementById("status").textContent = profile.status;
  document.getElementById("avatar").src = profile.avatar;
  document.title = profile.name;
}
loadProfile();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text || send.disabled) return;

  input.value = "";
  send.disabled = true;
  addMessage("user", text);
  history.push({ role: "user", content: text });
  const bubble = addMessage("assistant", "...");
  let reply = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history }),
    });
    if (!response.ok) throw new Error(`Server error ${response.status}`);

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      reply += decoder.decode(value, { stream: true });
      bubble.textContent = reply;
      box.scrollTop = box.scrollHeight;
    }
    if (!reply || reply.includes("[Error:")) throw new Error(reply || "Empty reply");
    history.push({ role: "assistant", content: reply });
  } catch (error) {
    bubble.textContent = error.message;
    history.pop(); // drop the unanswered message
  } finally {
    send.disabled = false;
    input.focus();
  }
});
