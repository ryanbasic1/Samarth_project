// Chat UI + client logic for Project Samarth
let chartInstance = null;

const chatContainer = document.getElementById("chat-container");
const userInput = document.getElementById("user-input");
const chatForm = document.getElementById("chat-form");
const voiceBtn = document.getElementById("voice-button");
const dtEl = document.getElementById("datetime");
const chartWrapper = document.getElementById("chart-wrapper");
const chartCanvas = document.getElementById("chart-canvas");

function updateDateTime() {
  const now = new Date();
  dtEl.textContent = now.toLocaleString();
}
updateDateTime();
setInterval(updateDateTime, 30_000);

function bubble(role, html) {
  const row = document.createElement("div");
  row.className = `msg ${role}`;
  const b = document.createElement("div");
  b.className = "bubble";
  b.innerHTML = html;
  row.appendChild(b);
  chatContainer.appendChild(row);
  chatContainer.scrollTop = chatContainer.scrollHeight;
  return row;
}

function typing() {
  const dots = "<span></span><span></span><span></span>";
  return bubble("bot", `<div class="typing">${dots}</div>`);
}

function setChart(data) {
  if (!data) {
    chartWrapper.hidden = true;
    return;
  }
  chartWrapper.hidden = false;
  const ctx = chartCanvas.getContext("2d");
  if (chartInstance) {
    chartInstance.destroy();
  }
  chartInstance = new Chart(ctx, {
    type: data.type || "bar",
    data: {
      labels: data.labels,
      datasets: [
        {
          label: data.title || "Rainfall (mm)",
          data: data.values,
          backgroundColor: "rgba(34,197,94,0.4)",
          borderColor: "rgba(34,197,94,1)",
          borderWidth: 1,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        title: { display: !!data.title, text: data.title },
      },
      scales: { y: { beginAtZero: true } },
    },
  });
}

async function askServer(message) {
  const res = await fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: message }),
  });
  if (!res.ok) {
    try {
      const j = await res.json();
      return { answer: j.answer || "Error" };
    } catch {
      return { answer: "Error" };
    }
  }
  return res.json();
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = userInput.value.trim();
  if (!message) return;
  bubble("user", escapeHtml(message));
  userInput.value = "";

  const t = typing();
  try {
    const data = await askServer(message);
    t.remove();
    bubble("bot", escapeHtml(data.answer || ""));
    setChart(data.chart);
  } catch (err) {
    t.remove();
    bubble("bot", "Sorry, I could not process your request.");
    setChart(null);
  }
});

function escapeHtml(str) {
  return str.replace(
    /[&<>"]+/g,
    (s) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[s])
  );
}

// Greet
bubble(
  "bot",
  "Hi! Ask me about 2019 rainfall by district. For example: <em>Which district had the highest rainfall in Karnataka?</em> or <em>Top 5 districts with lowest rainfall in Maharashtra</em>."
);

// Voice input via Web Speech API (graceful fallback)
let recognition;
let listening = false;
function setupVoice() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    if (voiceBtn) {
      voiceBtn.disabled = true;
      voiceBtn.title = "Voice input not supported in this browser";
    }
    return;
  }
  recognition = new SR();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.addEventListener("start", () => {
    listening = true;
    if (voiceBtn) voiceBtn.classList.add("listening");
    if (userInput) userInput.placeholder = "Listening… speak your question";
    const voiceIndicator = document.getElementById("voice-indicator");
    if (voiceIndicator) voiceIndicator.hidden = false;
  });
  recognition.addEventListener("end", () => {
    listening = false;
    if (voiceBtn) voiceBtn.classList.remove("listening");
    if (userInput)
      userInput.placeholder = "Ask about rainfall… Try: Top 5 lowest districts";
    if (voiceIndicator) voiceIndicator.hidden = true;
  });
  recognition.addEventListener("result", (ev) => {
    const transcript = Array.from(ev.results)
      .map((res) => res[0] && res[0].transcript)
      .join(" ")
      .trim();
    if (transcript) {
      userInput.value = transcript;
      // Auto-submit after speech
      chatForm.dispatchEvent(new Event("submit", { cancelable: true }));
    }
  });
}

function toggleVoice() {
  if (!recognition) return;
  try {
    if (!listening) {
      recognition.start();
    } else {
      // Immediate UI feedback when user taps again to stop
      const voiceIndicator = document.getElementById("voice-indicator");
      listening = false;
      if (voiceBtn) voiceBtn.classList.remove("listening");
      if (voiceIndicator) voiceIndicator.hidden = true;
      if (userInput)
        userInput.placeholder =
          "Ask about rainfall… Try: Top 5 lowest districts";
      recognition.stop();
    }
  } catch (e) {
    // ignore rapid toggles
  }
}

if (voiceBtn) {
  setupVoice();
  voiceBtn.addEventListener("click", toggleVoice);
}
