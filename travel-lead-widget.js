(function () {
  var script = document.currentScript;
  var API_URL = (script && script.getAttribute("data-api-url")) || "https://tourism-lead-agent-production.up.railway.app";
  var API_KEY = (script && script.getAttribute("data-api-key")) || "";
  var COMPANY = (script && script.getAttribute("data-company-name")) || "Us";
  var ACCENT = (script && script.getAttribute("data-accent-color")) || "#16a34a";
  var GREETING = (script && script.getAttribute("data-greeting")) || ("Hi! I'm your " + COMPANY + " travel assistant. What destination are you dreaming of?");

  var sessionId = "sess-" + Math.random().toString(36).slice(2) + Date.now();

  var style = document.createElement("style");
  style.textContent = "#tla-btn{position:fixed;bottom:24px;right:24px;width:56px;height:56px;border-radius:50%;background:" + ACCENT + ";border:none;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;z-index:99999;}" +
    "#tla-btn svg{width:28px;height:28px;fill:white;}" +
    "#tla-box{position:fixed;bottom:90px;right:24px;width:340px;height:480px;background:#fff;border-radius:16px;box-shadow:0 8px 30px rgba(0,0,0,.18);display:none;flex-direction:column;z-index:99999;overflow:hidden;font-family:system-ui,sans-serif;}" +
    "#tla-head{background:" + ACCENT + ";color:#fff;padding:14px 16px;font-weight:600;font-size:15px;display:flex;align-items:center;justify-content:space-between;}" +
    "#tla-head button{background:none;border:none;color:#fff;font-size:22px;cursor:pointer;line-height:1;}" +
    "#tla-msgs{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:8px;}" +
    ".tla-msg{max-width:80%;padding:9px 13px;border-radius:14px;font-size:13.5px;line-height:1.45;word-break:break-word;}" +
    ".tla-bot{background:#f1f5f9;color:#1e293b;align-self:flex-start;border-bottom-left-radius:4px;}" +
    ".tla-user{background:" + ACCENT + ";color:#fff;align-self:flex-end;border-bottom-right-radius:4px;}" +
    ".tla-typing{display:flex;gap:4px;align-items:center;padding:10px 14px;background:#f1f5f9;border-radius:14px;border-bottom-left-radius:4px;width:fit-content;}" +
    ".tla-dot{width:7px;height:7px;background:#94a3b8;border-radius:50%;animation:tla-bounce 1.2s infinite;}" +
    ".tla-dot:nth-child(2){animation-delay:.2s;}.tla-dot:nth-child(3){animation-delay:.4s;}" +
    "@keyframes tla-bounce{0%,60%,100%{transform:translateY(0);}30%{transform:translateY(-6px);}}" +
    "#tla-form{display:flex;padding:10px;border-top:1px solid #e2e8f0;gap:8px;}" +
    "#tla-input{flex:1;border:1px solid #cbd5e1;border-radius:8px;padding:8px 12px;font-size:13.5px;outline:none;resize:none;font-family:inherit;}" +
    "#tla-input:focus{border-color:" + ACCENT + ";}" +
    "#tla-send{background:" + ACCENT + ";color:#fff;border:none;border-radius:8px;padding:0 14px;cursor:pointer;font-size:18px;font-weight:bold;}";
  document.head.appendChild(style);

  var btn = document.createElement("button");
  btn.id = "tla-btn";
  btn.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/></svg>';
  document.body.appendChild(btn);

  var box = document.createElement("div");
  box.id = "tla-box";
  box.innerHTML = '<div id="tla-head"><span>&#128172; ' + COMPANY + '</span><button id="tla-close">&times;</button></div><div id="tla-msgs"></div><div id="tla-form"><textarea id="tla-input" rows="1" placeholder="Type a message..."></textarea><button id="tla-send">&#10148;</button></div>';
  document.body.appendChild(box);

  var msgs = document.getElementById("tla-msgs");
  var input = document.getElementById("tla-input");
  var opened = false;

  function addMsg(text, type) {
    var d = document.createElement("div");
    d.className = "tla-msg " + (type === "user" ? "tla-user" : "tla-bot");
    d.textContent = text;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function showTyping() {
    var d = document.createElement("div");
    d.className = "tla-typing"; d.id = "tla-typing";
    d.innerHTML = '<div class="tla-dot"></div><div class="tla-dot"></div><div class="tla-dot"></div>';
    msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight;
  }

  function removeTyping() {
    var t = document.getElementById("tla-typing");
    if (t) t.remove();
  }

  function send() {
    var text = input.value.trim();
    if (!text) return;
    addMsg(text, "user");
    input.value = "";
    showTyping();
    fetch(API_URL + "/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": API_KEY },
      body: JSON.stringify({ session_id: sessionId, message: text })
    }).then(function(r){ return r.json(); }).then(function(data){
      removeTyping();
      addMsg(data.message || "Sorry, something went wrong.", "bot");
    }).catch(function(){
      removeTyping();
      addMsg("Connection error. Please try again.", "bot");
    });
  }

  btn.addEventListener("click", function(){
    opened = !opened;
    box.style.display = opened ? "flex" : "none";
    if (opened && msgs.children.length === 0) addMsg(GREETING, "bot");
  });
  document.getElementById("tla-close").addEventListener("click", function(){
    opened = false; box.style.display = "none";
  });
  document.getElementById("tla-send").addEventListener("click", send);
  input.addEventListener("keydown", function(e){
    if (e.key === "Enter" && !e.shiftKey){ e.preventDefault(); send(); }
  });
})();
