/**
 * NSCET chatbot widget — self-contained, vanilla JS.
 * Builds its own DOM so it can be embedded into any page by just
 * including this file + style.css, without touching that page's HTML.
 */
(function () {
  const API_BASE_URL = "http://127.0.0.1:5000/api";
  const SESSION_STORAGE_KEY = "nscet_chatbot_session_id";

  const QUICK_ACTIONS = [
    { label: "Admissions", question: "How do I apply for admission?" },
    { label: "Placements", question: "Tell me about placements at NSCET." },
    { label: "Departments", question: "What departments does NSCET offer?" },
    { label: "Contact", question: "How can I contact the college?" },
  ];

  let panelEl, bodyEl, inputEl, sendBtn, welcomeEl;
  let sessionId = localStorage.getItem(SESSION_STORAGE_KEY) || null;

  function init() {
    injectWidget();
    bindEvents();
  }

  function injectWidget() {
    const launcher = createEl("button", "nscet-chatbot-launcher", {
      "aria-label": "Open NSCET chat assistant",
    });
    launcher.innerHTML = chatIconSvg();

    panelEl = createEl("div", "nscet-chatbot-panel");
    panelEl.innerHTML = `
      <div class="nscet-chatbot-header">
        <div class="nscet-chatbot-header__logo">NS</div>
        <div class="nscet-chatbot-header__text">
          <div class="nscet-chatbot-header__title">NSCET Assistant</div>
          <div class="nscet-chatbot-header__status">
            <span class="nscet-chatbot-header__status-dot"></span> Online
          </div>
        </div>
        <button class="nscet-chatbot-header__close" aria-label="Close chat">&times;</button>
      </div>
      <div class="nscet-chatbot-body"></div>
      <div class="nscet-chatbot-footer">
        <input type="text" class="nscet-chatbot-input" placeholder="Ask about admissions, placements, fees..." />
        <button class="nscet-chatbot-send" aria-label="Send message">${sendIconSvg()}</button>
      </div>
    `;

    document.body.appendChild(launcher);
    document.body.appendChild(panelEl);

    bodyEl = panelEl.querySelector(".nscet-chatbot-body");
    inputEl = panelEl.querySelector(".nscet-chatbot-input");
    sendBtn = panelEl.querySelector(".nscet-chatbot-send");

    renderWelcome();

    launcher.addEventListener("click", togglePanel);
    panelEl.querySelector(".nscet-chatbot-header__close").addEventListener("click", togglePanel);
  }

  function renderWelcome() {
    welcomeEl = createEl("div", "nscet-chatbot-welcome");
    welcomeEl.innerHTML = `
      <div class="nscet-chatbot-welcome__text">
        Hi! I'm the NSCET assistant. Ask me about admissions, placements, departments, fees, or accreditation.
      </div>
      <div class="nscet-chatbot-quick-actions"></div>
    `;
    const actionsEl = welcomeEl.querySelector(".nscet-chatbot-quick-actions");
    QUICK_ACTIONS.forEach((action) => {
      const btn = createEl("button", "nscet-chatbot-quick-action");
      btn.textContent = action.label;
      btn.addEventListener("click", () => sendMessage(action.question));
      actionsEl.appendChild(btn);
    });
    bodyEl.appendChild(welcomeEl);
  }

  function bindEvents() {
    sendBtn.addEventListener("click", handleSendClick);
    inputEl.addEventListener("keydown", (e) => {
      if (e.key === "Enter") handleSendClick();
    });
  }

  function handleSendClick() {
    const text = inputEl.value.trim();
    if (!text) return;
    inputEl.value = "";
    sendMessage(text);
  }

  function togglePanel() {
    panelEl.classList.toggle("is-open");
    if (panelEl.classList.contains("is-open")) {
      inputEl.focus();
    }
  }

  async function sendMessage(text) {
    appendMessage(text, "user");
    const typingEl = appendTypingIndicator();
    setSendingState(true);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, session_id: sessionId }),
      });

      if (!response.ok) throw new Error(`Server responded ${response.status}`);

      const data = await response.json();
      sessionId = data.session_id;
      localStorage.setItem(SESSION_STORAGE_KEY, sessionId);

      typingEl.remove();
      appendMessage(data.answer, "bot");
      appendSources(data.sources);
    } catch (err) {
      typingEl.remove();
      appendMessage(
        "Sorry, I couldn't reach the assistant right now. Please make sure the backend server is running and try again.",
        "bot"
      );
    } finally {
      setSendingState(false);
    }
  }

  function appendMessage(text, sender) {
    const msgEl = createEl("div", `nscet-chatbot-msg nscet-chatbot-msg--${sender}`);
    msgEl.textContent = text;
    bodyEl.appendChild(msgEl);
    scrollToBottom();
    return msgEl;
  }

  function appendSources(sources) {
    if (!sources || sources.length === 0) return;
    const wrapEl = createEl("div", "nscet-chatbot-sources");
    sources.forEach((source) => {
      const chip = document.createElement("a");
      chip.className = "nscet-chatbot-source-chip";
      chip.href = source.url;
      chip.target = "_blank";
      chip.rel = "noopener noreferrer";
      chip.textContent = source.title;
      wrapEl.appendChild(chip);
    });
    bodyEl.appendChild(wrapEl);
    scrollToBottom();
  }

  function appendTypingIndicator() {
    const el = createEl("div", "nscet-chatbot-typing");
    el.innerHTML = "<span></span><span></span><span></span>";
    bodyEl.appendChild(el);
    scrollToBottom();
    return el;
  }

  function setSendingState(isSending) {
    sendBtn.disabled = isSending;
    inputEl.disabled = isSending;
  }

  function scrollToBottom() {
    bodyEl.scrollTop = bodyEl.scrollHeight;
  }

  function createEl(tag, className, attrs) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (attrs) {
      Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    }
    return el;
  }

  function chatIconSvg() {
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>
    </svg>`;
  }

  function sendIconSvg() {
    return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <line x1="22" y1="2" x2="11" y2="13"/>
      <polygon points="22 2 15 22 11 13 2 9 22 2"/>
    </svg>`;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
