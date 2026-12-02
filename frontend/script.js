const form = document.getElementById("scan-form");
const input = document.getElementById("url-input");
const button = document.getElementById("scan-button");
const loading = document.getElementById("loading");
const results = document.getElementById("results");
const errorBox = document.getElementById("error-message");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const url = input.value.trim();
  if (!url) return;

  errorBox.hidden = true;
  results.hidden = true;
  loading.hidden = false;
  button.disabled = true;
  button.querySelector("span:first-child").textContent = "Scanning...";

  try {
    const response = await fetch("/api/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to scan this website.");
    renderResults(data);
  } catch (error) {
    errorBox.textContent = error.message || "Something went wrong. Please try again.";
    errorBox.hidden = false;
  } finally {
    loading.hidden = true;
    button.disabled = false;
    button.querySelector("span:first-child").textContent = "Analyze website";
  }
});

function renderResults(data) {
  document.getElementById("scan-target").textContent = data.url;
  document.getElementById("score-value").textContent = data.score;
  document.getElementById("grade").textContent = data.grade;
  document.getElementById("grade-label").textContent = data.label;
  document.getElementById("score-description").textContent =
    `${data.summary.passed} checks passed and ${data.summary.failed} need attention.`;
  document.getElementById("passed-count").textContent = data.summary.passed;
  document.getElementById("failed-count").textContent = data.summary.failed;
  document.getElementById("info-count").textContent = data.summary.info;
  document.getElementById("http-status").textContent = data.status_code;
  document.getElementById("check-count").textContent = `${data.checks.length} checks`;

  const ring = document.getElementById("score-ring");
  const angle = Math.round(data.score * 3.6);
  ring.style.background = `conic-gradient(var(--cyan) ${angle}deg, #26354a ${angle}deg)`;

  const list = document.getElementById("checks-list");
  list.replaceChildren();
  data.checks.forEach((check) => {
    const card = document.createElement("article");
    card.className = "check-card";

    const left = document.createElement("div");
    const title = document.createElement("div");
    title.className = "check-title";
    const icon = document.createElement("span");
    icon.className = `stat-dot ${check.status}`;
    const name = document.createElement("span");
    name.textContent = check.name;
    title.append(icon, name);

    const details = document.createElement("p");
    details.className = "check-details";
    details.textContent = check.details;

    const recommendation = document.createElement("p");
    recommendation.className = "recommendation";
    const label = document.createElement("b");
    label.textContent = "Recommendation: ";
    recommendation.append(label, document.createTextNode(check.recommendation));
    left.append(title, details, recommendation);

    const status = document.createElement("span");
    status.className = `status-pill ${check.status}`;
    status.textContent = check.status === "info" ? "Info" : check.status;
    card.append(left, status);
    list.append(card);
  });

  results.hidden = false;
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}
