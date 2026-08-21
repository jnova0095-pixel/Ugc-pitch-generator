let niches = {};
let companies = [];
let lastResults = null;

async function init() {
  const [statusRes, nichesRes] = await Promise.all([
    fetch("/api/status").then(r => r.json()),
    fetch("/api/niches").then(r => r.json()),
  ]);
  niches = nichesRes;

  const select = document.getElementById("f_niche");
  select.innerHTML = Object.entries(niches).map(([key, label]) => `<option value="${key}">${label}</option>`).join("");

  const banner = document.getElementById("statusBanner");
  banner.style.display = "block";
  if (statusRes.has_api_key) {
    banner.className = "banner live";
    banner.textContent = "Live — ANTHROPIC_API_KEY is set. Generation will call Claude and use real API credits.";
  } else {
    banner.className = "banner mock";
    banner.textContent = "Mock mode — no ANTHROPIC_API_KEY set on the server. Generation will return placeholder text so you can test the flow.";
  }
}

document.querySelectorAll(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
    tab.classList.add("active");
    document.getElementById(`tab-${tab.dataset.tab}`).classList.add("active");
  });
});

document.getElementById("addCompanyBtn").addEventListener("click", () => {
  const company = {
    company_name: document.getElementById("f_company_name").value.trim(),
    contact_first_name: document.getElementById("f_first_name").value.trim(),
    contact_email: document.getElementById("f_email").value.trim(),
    niche_category: document.getElementById("f_niche").value,
    brand_specific_observation: document.getElementById("f_observation").value.trim(),
  };
  if (!company.company_name || !company.contact_first_name || !company.brand_specific_observation) {
    showError("Fill in company name, contact first name, and the brand-specific observation before adding.");
    return;
  }
  clearError();
  companies.push(company);
  renderCompanyList();
  ["f_company_name", "f_first_name", "f_email", "f_observation"].forEach(id => document.getElementById(id).value = "");
});

function renderCompanyList() {
  const el = document.getElementById("companyList");
  if (companies.length === 0) {
    el.innerHTML = "";
    return;
  }
  el.innerHTML = companies.map((c, i) => `
    <div class="company-row">
      <span>${escapeHtml(c.company_name)}</span>
      <span>${escapeHtml(c.contact_first_name)}</span>
      <span>${escapeHtml(c.contact_email)}</span>
      <span>${escapeHtml(niches[c.niche_category] || c.niche_category)}</span>
      <span title="${escapeHtml(c.brand_specific_observation)}">${escapeHtml(truncate(c.brand_specific_observation, 40))}</span>
      <button class="link" data-remove="${i}">remove</button>
    </div>
  `).join("");
  el.querySelectorAll("[data-remove]").forEach(btn => {
    btn.addEventListener("click", () => {
      companies.splice(parseInt(btn.dataset.remove, 10), 1);
      renderCompanyList();
    });
  });
}

document.getElementById("generateBtn").addEventListener("click", async () => {
  clearError();
  const activeTab = document.querySelector(".tab.active").dataset.tab;
  const mock = document.getElementById("mockToggle").checked;
  const btn = document.getElementById("generateBtn");
  btn.disabled = true;
  btn.innerHTML = `<span class="spinner"></span>Generating...`;

  try {
    let data;
    if (activeTab === "csv") {
      const fileInput = document.getElementById("csvFile");
      if (!fileInput.files.length) {
        showError("Choose a CSV file first.");
        return;
      }
      const form = new FormData();
      form.append("file", fileInput.files[0]);
      const resp = await fetch(`/api/generate-csv?mock=${mock}`, { method: "POST", body: form });
      data = await handleResponse(resp);
    } else {
      if (companies.length === 0) {
        showError("Add at least one company first.");
        return;
      }
      const resp = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ companies, mock }),
      });
      data = await handleResponse(resp);
    }
    if (data) {
      lastResults = data;
      renderResults(data);
    }
  } catch (e) {
    showError(e.message || String(e));
  } finally {
    btn.disabled = false;
    btn.textContent = "Generate sequences";
  }
});

async function handleResponse(resp) {
  if (!resp.ok) {
    const body = await resp.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${resp.status})`);
  }
  return resp.json();
}

function renderResults(data) {
  const panel = document.getElementById("resultsPanel");
  panel.style.display = "block";

  const warningsEl = document.getElementById("repetitionWarnings");
  const warnings = data.repetition_warnings || {};
  if (Object.keys(warnings).length > 0) {
    warningsEl.innerHTML = `<div class="warning-box"><strong>Repetition warnings</strong> — these companies have suspiciously similar openings, check before export:<br>` +
      Object.entries(warnings).map(([email, groups]) =>
        groups.map(g => `${email}: ${g.map(escapeHtml).join(", ")}`).join("<br>")
      ).join("<br>") + `</div>`;
  } else {
    warningsEl.innerHTML = "";
  }

  const listEl = document.getElementById("resultsList");
  if (!data.results || data.results.length === 0) {
    listEl.innerHTML = `<div class="empty-state">No results.</div>`;
    return;
  }

  listEl.innerHTML = data.results.map((r, i) => {
    const flagged = Object.values(r.style_check || {}).some(v => !v.passes);
    const emails = [1, 2, 3, 4, 5, 6].map(n => {
      const key = `email_${n}`;
      const e = (r.draft || {})[key] || {};
      const sc = (r.style_check || {})[key] || {};
      const badge = sc.passes ? `<span class="badge pass">passes</span>` : `<span class="badge fail">flagged</span>`;
      const violations = (sc.violations && sc.violations.length)
        ? `<div class="violations">${sc.violations.map(escapeHtml).join(", ")}</div>` : "";
      return `
        <div class="email-block">
          <div class="subject">Email ${n}: ${escapeHtml(e.subject || "")} ${badge}</div>
          <div class="body">${escapeHtml(e.body || "")}</div>
          ${violations}
        </div>`;
    }).join("");

    return `
      <div class="company-card">
        <div class="company-card-header" data-toggle="${i}">
          <div>
            <div class="name">${escapeHtml(r.company_name)}</div>
            <div class="meta">${escapeHtml(r.contact_email || "")} · ${escapeHtml(niches[r.niche_category] || r.niche_category)}</div>
          </div>
          <div>${flagged ? `<span class="badge fail">needs review</span>` : `<span class="badge pass">style check clean</span>`}</div>
        </div>
        <div class="company-card-body" id="card-body-${i}">
          <div class="concept"><strong>Concept idea:</strong> ${escapeHtml((r.draft || {}).concept_idea || "")}</div>
          ${emails}
        </div>
      </div>`;
  }).join("");

  listEl.querySelectorAll("[data-toggle]").forEach(header => {
    header.addEventListener("click", () => {
      document.getElementById(`card-body-${header.dataset.toggle}`).classList.toggle("open");
    });
  });
}

document.getElementById("downloadJsonBtn").addEventListener("click", () => {
  if (!lastResults) return;
  downloadBlob(JSON.stringify(lastResults, null, 2), "generated_sequences.json", "application/json");
});

document.getElementById("downloadCsvBtn").addEventListener("click", () => {
  if (!lastResults) return;
  const rows = [["company_name", "contact_email", "email_num", "subject", "body", "style_passes"]];
  for (const r of lastResults.results) {
    for (let n = 1; n <= 6; n++) {
      const key = `email_${n}`;
      const e = (r.draft || {})[key] || {};
      const passes = ((r.style_check || {})[key] || {}).passes ?? "";
      rows.push([r.company_name, r.contact_email || "", n, e.subject || "", e.body || "", passes]);
    }
  }
  const csv = rows.map(row => row.map(csvCell).join(",")).join("\n");
  downloadBlob(csv, "review.csv", "text/csv");
});

function csvCell(v) {
  const s = String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

function downloadBlob(content, filename, mime) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function showError(msg) {
  const box = document.getElementById("errorBox");
  box.style.display = "block";
  box.textContent = msg;
}

function clearError() {
  const box = document.getElementById("errorBox");
  box.style.display = "none";
  box.textContent = "";
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function truncate(s, n) {
  return s.length > n ? s.slice(0, n) + "…" : s;
}

init();
