const initialData = JSON.parse(document.getElementById("initial-data").textContent);

const form = document.getElementById("convert-form");
const amountInput = document.getElementById("amount");
const fromSelect = document.getElementById("from-currency");
const toSelect = document.getElementById("to-currency");
const swapBtn = document.getElementById("swap-btn");
const errorBox = document.getElementById("error-box");
const resultBox = document.getElementById("result-box");
const resultValue = document.getElementById("result-value");
const resultMeta = document.getElementById("result-meta");
const summaryBody = document.getElementById("summary-body");
const totalBadge = document.getElementById("total-badge");
const historyList = document.getElementById("history-list");
const clearHistoryBtn = document.getElementById("clear-history-btn");

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function formatCounts(obj) {
  const entries = Object.entries(obj || {});
  if (!entries.length) return "None yet";
  return entries.map(([code, count]) => `${code}: ${count}`).join(" · ");
}

function renderSummary(summary) {
  const total = summary.total_conversions || 0;
  totalBadge.textContent = `${total} total`;
  summaryBody.innerHTML = `
    <div class="summary-box">
      <strong>From Currencies</strong>
      <span>${formatCounts(summary.from_counts)}</span>
    </div>
    <div class="summary-box">
      <strong>To Currencies</strong>
      <span>${formatCounts(summary.to_counts)}</span>
    </div>
  `;
}

function renderHistory(history) {
  if (!history || !history.length) {
    historyList.innerHTML = `<p class="muted">No conversions recorded yet.</p>`;
    return;
  }

  historyList.innerHTML = [...history]
    .reverse()
    .map((item) => {
      const mode = item.is_live ? "LIVE" : "OFFLINE";
      return `
        <div class="history-item">
          <span><strong>${item.amount} ${item.from}</strong> → <strong>${item.result} ${item.to}</strong></span>
          <span class="muted">${mode}</span>
        </div>
      `;
    })
    .join("");
}

async function runConversion() {
  hideError();
  const payload = {
    amount: amountInput.value,
    from_currency: fromSelect.value,
    to_currency: toSelect.value,
  };

  const response = await fetch("/api/convert", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await response.json();
  if (!response.ok || !data.ok) {
    showError(data.error || "Could not convert currency.");
    return;
  }

  resultBox.classList.remove("hidden");
  resultValue.textContent = `${data.result.toLocaleString()} ${data.to_currency}`;
  resultMeta.textContent = `${Number(data.amount).toLocaleString()} ${data.from_currency} · 1 ${data.from_currency} = ${data.unit_rate} ${data.to_currency} · ${data.is_live ? "LIVE" : "OFFLINE"}`;

  renderSummary(data.summary);
  renderHistory(data.history);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  runConversion();
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    amountInput.value = chip.dataset.amount;
    runConversion();
  });
});

swapBtn.addEventListener("click", () => {
  const temp = fromSelect.value;
  fromSelect.value = toSelect.value;
  toSelect.value = temp;
  if (amountInput.value) {
    runConversion();
  }
});

clearHistoryBtn.addEventListener("click", async () => {
  const response = await fetch("/api/history/clear", { method: "POST" });
  const data = await response.json();
  if (data.ok) {
    renderSummary(data.summary);
    renderHistory(data.history);
  }
});

renderSummary(initialData.summary);
renderHistory(initialData.history);
