import { useState, useEffect, useRef } from "react";

const API_URL = typeof __API_URL__ !== "undefined" ? __API_URL__ : "http://localhost:8000";

function getSessionId() {
  let id = localStorage.getItem("tla_session_id");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("tla_session_id", id);
  }
  return id;
}

const styles = {
  bubble: {
    position: "fixed", bottom: 24, right: 24, zIndex: 9999,
    width: 52, height: 52, borderRadius: "50%",
    background: "#2563eb", color: "#fff", fontSize: 24,
    display: "flex", alignItems: "center", justifyContent: "center",
    cursor: "pointer", boxShadow: "0 4px 16px rgba(0,0,0,0.18)",
    border: "none", transition: "transform 0.2s",
  },
  window: {
    position: "fixed", bottom: 88, right: 24, zIndex: 9999,
    width: 360, maxHeight: 520, borderRadius: 16,
    background: "#fff", boxShadow: "0 8px 40px rgba(0,0,0,0.18)",
    display: "flex", flexDirection: "column", overflow: "hidden",
    fontFamily: "sans-serif",
  },
  header: {
    background: "#2563eb", color: "#fff",
    padding: "14px 18px", fontWeight: 700, fontSize: 15,
    display: "flex", alignItems: "center", gap: 10,
  },
  messages: {
    flex: 1, overflowY: "auto", padding: "14px 16px",
    display: "flex", flexDirection: "column", gap: 10,
  },
  msgUser: {
    alignSelf: "flex-end", background: "#2563eb", color: "#fff",
    borderRadius: "16px 16px 4px 16px", padding: "8px 14px",
    maxWidth: "80%", fontSize: 14, lineHeight: 1.45,
  },
  msgBot: {
    alignSelf: "flex-start", background: "#f1f5f9", color: "#1e293b",
    borderRadius: "16px 16px 16px 4px", padding: "8px 14px",
    maxWidth: "80%", fontSize: 14, lineHeight: 1.45,
  },
  inputRow: {
    display: "flex", borderTop: "1px solid #e2e8f0", padding: "10px 12px", gap: 8,
  },
  input: {
    flex: 1, border: "1px solid #e2e8f0", borderRadius: 24,
    padding: "8px 14px", fontSize: 14, outline: "none",
    fontFamily: "inherit",
  },
  sendBtn: {
    background: "#2563eb", color: "#fff", border: "none",
    borderRadius: "50%", width: 36, height: 36, cursor: "pointer",
    fontSize: 16, display: "flex", alignItems: "center", justifyContent: "center",
  },
  typing: {
    alignSelf: "flex-start", color: "#94a3b8", fontSize: 13,
    padding: "4px 14px",
  },
};

export default function ChatWidget({ apiKey, greeting, accentColor, companyName }) {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [started, setStarted] = useState(false);
  const bottomRef = useRef(null);
  const sessionId = getSessionId();

  const accent = accentColor || "#2563eb";

  // Kick off with greeting on first open
  useEffect(() => {
    if (open && !started) {
      setStarted(true);
      const hello = greeting || `Hi there! I'm your travel assistant from ${companyName || "us"}. I'd love to help you plan an amazing trip. What's your name?`;
      setMessages([{ role: "assistant", content: hello }]);
    }
  }, [open]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function send() {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: text }]);
    setLoading(true);

    try {
      const res = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey,
        },
        body: JSON.stringify({ session_id: sessionId, message: text }),
      });
      const data = await res.json();
      setMessages((m) => [...m, { role: "assistant", content: data.message }]);
    } catch {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: "Sorry, something went wrong. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {open && (
        <div style={styles.window}>
          <div style={{ ...styles.header, background: accent }}>
            <span>✈️</span>
            <span>{companyName || "Travel Assistant"}</span>
            <button
              onClick={() => setOpen(false)}
              style={{ marginLeft: "auto", background: "none", border: "none", color: "#fff", fontSize: 18, cursor: "pointer" }}
            >×</button>
          </div>

          <div style={styles.messages}>
            {messages.map((m, i) => (
              <div key={i} style={m.role === "user" ? { ...styles.msgUser, background: accent } : styles.msgBot}>
                {m.content}
              </div>
            ))}
            {loading && <div style={styles.typing}>typing...</div>}
            <div ref={bottomRef} />
          </div>

          <div style={styles.inputRow}>
            <input
              style={styles.input}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder="Type a message..."
              disabled={loading}
            />
            <button style={{ ...styles.sendBtn, background: accent }} onClick={send} disabled={loading}>
              ➤
            </button>
          </div>
        </div>
      )}

      <button
        style={{ ...styles.bubble, background: accent }}
        onClick={() => setOpen((o) => !o)}
      >
        {open ? "×" : "✈️"}
      </button>
    </>
  );
}
