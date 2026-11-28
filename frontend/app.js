const API_BASE = "";

const state = {
  sessionId: crypto.randomUUID(),
  history: [],
  currentRun: null,
  viewMode: "tabs", // "tabs" | "all"
  activeTabKey: "idea_validation",
};

const els = {
  apiStatusBadge: document.getElementById("apiStatusBadge"),
  printReportBtn: document.getElementById("printReportBtn"),
  printTitle: document.getElementById("printTitle"),
  printMeta: document.getElementById("printMeta"),
  strategyForm: document.getElementById("strategyForm"),
  startupIdea: document.getElementById("startupIdea"),
  analyzeBtn: document.getElementById("analyzeBtn"),
  sampleIdeaBtn: document.getElementById("sampleIdeaBtn"),
  pipelineSteps: Array.from(document.querySelectorAll("#pipelineSteps li")),
  historyList: document.getElementById("historyList"),
  runMeta: document.getElementById("runMeta"),
  viewModeSwitch: document.getElementById("viewModeSwitch"),
  tabViewBtn: document.getElementById("tabViewBtn"),
  allViewBtn: document.getElementById("allViewBtn"),
  errorBanner: document.getElementById("errorBanner"),
  keysUsedBar: document.getElementById("keysUsedBar"),
  summaryStrip: document.getElementById("summaryStrip"),
  sectionTabs: document.getElementById("sectionTabs"),
  emptyState: document.getElementById("emptyState"),
  reportContainer: document.getElementById("reportContainer"),
};

const SECTIONS = [
  { key: "idea_validation", tabLabel: "01 Validation", title: "1. Startup Idea Validation" },
  { key: "market_research", tabLabel: "02 Market", title: "2. Market Research (TAM / SAM / SOM)" },
  { key: "competitor_analysis", tabLabel: "03 Competitors", title: "3. Competitor Analysis" },
  { key: "business_model", tabLabel: "04 Business Model", title: "4. Business Model & Monetization" },
  { key: "financial_planning", tabLabel: "05 Financials", title: "5. Financial Planning & Break-Even" },
  { key: "investor_pitch", tabLabel: "06 Investor Pitch", title: "6. Investor Pitch & Go-To-Market" },
];

function formatLabel(fieldName) {
  return fieldName
    .replaceAll("_", " ")
    .replace(/\b\w/g, (ch) => ch.toUpperCase());
}

function setPipelineProgress(mode) {
  els.pipelineSteps.forEach((li, idx) => {
    li.classList.remove("active", "done");
    if (mode === "running") {
      if (idx === 0) li.classList.add("active");
    } else if (mode === "done") {
      li.classList.add("done");
    }
  });
}

function showError(message) {
  els.errorBanner.textContent = message;
  els.errorBanner.classList.remove("hidden");
}

function clearError() {
  els.errorBanner.textContent = "";
  els.errorBanner.classList.add("hidden");
}

function renderValue(value) {
  if (Array.isArray(value)) {
    const ul = document.createElement("ul");
    value.forEach((item) => {
      const li = document.createElement("li");
      if (item && typeof item === "object") {
        const parts = Object.entries(item).map(
          ([k, v]) =>
            `<strong>${formatLabel(k)}:</strong> ${Array.isArray(v) ? v.join(", ") : String(v)}`
        );
        li.innerHTML = parts.join(" &middot; ");
      } else {
        li.textContent = String(item);
      }
      ul.appendChild(li);
    });
    return ul;
  }

  if (value && typeof value === "object") {
    const div = document.createElement("div");
    Object.entries(value).forEach(([k, v]) => {
      const p = document.createElement("p");
      p.innerHTML = `<strong>${formatLabel(k)}:</strong> ${Array.isArray(v) ? v.join(", ") : String(v)}`;
      div.appendChild(p);
    });
    return div;
  }

  const p = document.createElement("p");
  p.textContent = String(value ?? "N/A");
  return p;
}

function renderKeysUsed(keysUsed = {}) {
  els.keysUsedBar.innerHTML = "";
  const entries = Object.entries(keysUsed);
  if (!entries.length) {
    els.keysUsedBar.classList.add("hidden");
    return;
  }

  entries.forEach(([step, keyLabel]) => {
    const chip = document.createElement("span");
    chip.className = "key-chip";
    chip.textContent = `${formatLabel(step)}: ${keyLabel}`;
    els.keysUsedBar.appendChild(chip);
  });
  els.keysUsedBar.classList.remove("hidden");
}

function renderSummaryStrip(report = {}) {
  const modelText = report.business_model?.recommended_model || "Strategy Ready";
  const breakEvenText = report.financial_planning?.break_even_analysis || "See Financials";
  const audienceList = report.idea_validation?.target_audience;
  const audienceText = Array.isArray(audienceList) && audienceList.length
    ? audienceList.slice(0, 2).join(", ")
    : "See Validation";

  const cards = [
    { label: "Recommended Model", value: modelText },
    { label: "Target Segments", value: audienceText },
    { label: "Break-Even Outlook", value: breakEvenText },
  ];

  els.summaryStrip.innerHTML = "";
  cards.forEach((cardData) => {
    const card = document.createElement("div");
    card.className = "summary-card";

    const label = document.createElement("div");
    label.className = "summary-label";
    label.textContent = cardData.label;

    const val = document.createElement("div");
    val.className = "summary-value";
    val.textContent = cardData.value;

    card.appendChild(label);
    card.appendChild(val);
    els.summaryStrip.appendChild(card);
  });

  els.summaryStrip.classList.remove("hidden");
}

function renderTabs() {
  els.sectionTabs.innerHTML = "";
  if (state.viewMode !== "tabs") {
    els.sectionTabs.classList.add("hidden");
    return;
  }

  SECTIONS.forEach((sec) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `tab-btn${state.activeTabKey === sec.key ? " active" : ""}`;
    btn.textContent = sec.tabLabel;
    btn.addEventListener("click", () => {
      state.activeTabKey = sec.key;
      renderTabs();
      applyCardVisibility();
    });
    els.sectionTabs.appendChild(btn);
  });

  els.sectionTabs.classList.remove("hidden");
}

function applyCardVisibility() {
  const cards = Array.from(els.reportContainer.querySelectorAll(".agent-card"));
  cards.forEach((card) => {
    const key = card.dataset.sectionKey;
    if (state.viewMode === "all") {
      card.classList.remove("hidden");
    } else {
      card.classList.toggle("hidden", key !== state.activeTabKey);
    }
  });
}

function renderReport(runRecord) {
  state.currentRun = runRecord;
  clearError();
  els.emptyState.classList.add("hidden");
  els.viewModeSwitch.classList.remove("hidden");
  els.reportContainer.classList.remove("hidden");
  els.reportContainer.innerHTML = "";

  const report = runRecord.report || {};
  els.runMeta.textContent = `Model: ${runRecord.model} · Run ID: ${runRecord.run_id.slice(0, 8)}`;
  els.printTitle.textContent = runRecord.startup_idea;
  els.printMeta.textContent = `Generated with ${runRecord.model} · Run ID: ${runRecord.run_id.slice(0, 8)}`;

  renderKeysUsed(runRecord.active_keys_used);
  renderSummaryStrip(report);

  if (runRecord.errors && runRecord.errors.length > 0) {
    showError(`Some steps reported issues: ${runRecord.errors.join(" ; ")}`);
  }

  SECTIONS.forEach(({ key, title }) => {
    const sectionData = report[key] || {};
    const card = document.createElement("article");
    card.className = "agent-card";
    card.dataset.sectionKey = key;

    const heading = document.createElement("h3");
    heading.textContent = title;
    card.appendChild(heading);

    const grid = document.createElement("div");
    grid.className = "field-grid";

    Object.entries(sectionData).forEach(([fieldKey, fieldValue]) => {
      const block = document.createElement("div");
      block.className = "field-block";

      const label = document.createElement("span");
      label.className = "field-label";
      label.textContent = formatLabel(fieldKey);

      block.appendChild(label);
      block.appendChild(renderValue(fieldValue));
      grid.appendChild(block);
    });

    card.appendChild(grid);
    els.reportContainer.appendChild(card);
  });

  renderTabs();
  applyCardVisibility();
  els.printReportBtn.disabled = false;
  setPipelineProgress("done");
}

function renderHistory() {
  els.historyList.innerHTML = "";
  if (!state.history.length) {
    const li = document.createElement("li");
    li.className = "muted-item";
    li.textContent = "No strategy runs yet in this session.";
    els.historyList.appendChild(li);
    return;
  }

  [...state.history].reverse().forEach((item) => {
    const li = document.createElement("li");
    li.className = "history-item";
    li.textContent = item.startup_idea;
    li.addEventListener("click", () => {
      els.startupIdea.value = item.startup_idea;
      renderReport(item);
    });
    els.historyList.appendChild(li);
  });
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    if (!res.ok) throw new Error("Health check failed");
    const data = await res.json();
    els.apiStatusBadge.textContent = `API Online · ${data.configured_keys} Groq Key${data.configured_keys === 1 ? "" : "s"}`;
    els.apiStatusBadge.classList.add("online");
  } catch {
    els.apiStatusBadge.textContent = "API Offline";
    els.apiStatusBadge.classList.remove("online");
  }
}

els.tabViewBtn.addEventListener("click", () => {
  state.viewMode = "tabs";
  els.tabViewBtn.classList.add("active");
  els.allViewBtn.classList.remove("active");
  renderTabs();
  applyCardVisibility();
});

els.allViewBtn.addEventListener("click", () => {
  state.viewMode = "all";
  els.allViewBtn.classList.add("active");
  els.tabViewBtn.classList.remove("active");
  renderTabs();
  applyCardVisibility();
});

els.sampleIdeaBtn.addEventListener("click", () => {
  els.startupIdea.value =
    "An AI-assisted inventory and reorder planner for independent pharmacies and grocery stores that flags slow-moving stock and suggests restock quantities based on weekly sales trends.";
});

els.printReportBtn.addEventListener("click", () => {
  const previousMode = state.viewMode;
  state.viewMode = "all";
  applyCardVisibility();

  window.print();

  state.viewMode = previousMode;
  renderTabs();
  applyCardVisibility();
});

els.strategyForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();

  const ideaText = els.startupIdea.value.trim();
  if (ideaText.length < 10) {
    showError("Please enter at least 10 characters describing your startup idea.");
    return;
  }

  els.analyzeBtn.disabled = true;
  els.analyzeBtn.textContent = "Running 6 Agents...";
  setPipelineProgress("running");

  try {
    const response = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        startup_idea: ideaText,
        session_id: state.sessionId,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Failed to generate startup strategy.");
    }

    state.history.push(data);
    renderHistory();
    renderReport(data);
  } catch (err) {
    setPipelineProgress("idle");
    showError(err.message || "Unexpected error while running strategy workflow.");
  } finally {
    els.analyzeBtn.disabled = false;
    els.analyzeBtn.textContent = "Run 6-Agent Strategy";
  }
});

checkHealth();
renderHistory();