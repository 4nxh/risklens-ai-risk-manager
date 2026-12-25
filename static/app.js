function pct(x) { return (x * 100).toFixed(1) + "%"; }

function pill(decision) {
  return '<span class="pill ' + decision + '">' +
    decision.charAt(0).toUpperCase() + decision.slice(1) + "</span>";
}

async function load() {
  const res = await fetch("/api/cases?seed=42&count=600");
  const data = await res.json();
  const m = data.metrics;

  const cards = [
    [m.total, "Synthetic cases scored"],
    [m.decisions.approve, "Approved"],
    [m.decisions.review, "Sent to review"],
    [m.decisions.reject, "Rejected"],
    [pct(m.precision), "Precision (flagged = fraud)"],
    [pct(m.recall), "Recall (fraud flagged)"],
  ];
  document.getElementById("metricCards").innerHTML = cards.map(function (c) {
    return '<div class="card"><div class="value">' + c[0] +
      '</div><div class="label">' + c[1] + "</div></div>";
  }).join("");

  document.getElementById("evalText").textContent =
    "On " + m.total + " synthetic cases (" + m.fraud + " fraud, " + m.genuine +
    " genuine), the engine flagged " + (m.tp + m.fp) + " cases for review or " +
    "rejection. Accuracy " + pct(m.accuracy) + ", F1 " + m.f1 + ".";

  document.getElementById("matrix").innerHTML =
    "<tr><th></th><th>Flagged (review/reject)</th><th>Approved</th></tr>" +
    "<tr><th>True fraud</th><td>" + m.tp + " caught</td><td>" + m.fn + " missed</td></tr>" +
    "<tr><th>True genuine</th><td>" + m.fp + " false alarms</td><td>" + m.tn + " passed</td></tr>";

  const tbody = document.querySelector("#cases tbody");
  tbody.innerHTML = data.cases.map(function (c) {
    const top = c.signals.slice(0, 3).map(function (s) {
      return s.name + " (" + (s.points > 0 ? "+" : "") + s.points + ")";
    }).join(", ");
    return "<tr><td>" + c.case_id + "</td><td>" + c.merchant + "</td>" +
      "<td>Rs " + c.amount_inr.toLocaleString("en-IN") + "</td>" +
      "<td><strong>" + c.score + "</strong>" +
      '<div class="scorebar"><i style="width:' + c.score + '%"></i></div></td>' +
      "<td>" + pill(c.decision) + "</td><td>" + c.label + "</td>" +
      '<td class="signals">' + top + "</td></tr>";
  }).join("");
}

document.getElementById("scoreForm").addEventListener("submit", async function (e) {
  e.preventDefault();
  const form = new FormData(e.target);
  const features = {
    account_age_days: Number(form.get("account_age_days")),
    velocity_1h: Number(form.get("velocity_1h")),
    amount_ratio: Number(form.get("amount_ratio")),
    chargebacks_90d: Number(form.get("chargebacks_90d")),
    device_shared: Number(form.get("device_shared")),
    refund_rate: Number(form.get("refund_rate")),
    doc_mismatch: form.get("doc_mismatch") === "on",
    doc_quality_low: form.get("doc_quality_low") === "on",
    doc_verified: form.get("doc_verified") === "on",
    geo_mismatch: form.get("geo_mismatch") === "on",
    night_burst: form.get("night_burst") === "on",
  };
  const res = await fetch("/api/score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(features),
  });
  const r = await res.json();
  const items = r.signals.map(function (s) {
    return "<li><strong>" + s.name + "</strong> (" +
      (s.points > 0 ? "+" : "") + s.points + "): " + s.detail + "</li>";
  }).join("");
  document.getElementById("scoreResult").innerHTML =
    '<div class="resultbox"><strong>Score ' + r.score + " / 100</strong> " +
    pill(r.decision) + "<ul>" + items + "</ul></div>";
});

load();
