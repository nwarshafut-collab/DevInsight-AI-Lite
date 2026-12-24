function renderBars(containerId, counts) {
const container = document.getElementById(containerId);
if (!container) return;
const labels = JSON.parse(container.dataset.labels);
const total = Object.values(counts).reduce((sum, c) => sum + c, 0);
container.replaceChildren();
for (const [value, label] of Object.entries(labels)) {
const count = counts[value] ?? 0;
const percent = total === 0 ? 0 : Math.round((count / total) * 100);
const row = createElement("div", { className: "mb-2" });
const header = createElement("div", { className: "d-flex justify-content-between small mb-1" });
header.append(createElement("span", { text: label }), createElement("span", { text: String(count) }));
const progress = createElement("div", { className: "progress" });
progress.style.height = "8px";
const bar = createElement("div", { className: "progress-bar bg-primary" });
bar.style.width = ${percent}%;
bar.setAttribute("role", "progressbar");
bar.setAttribute("aria-label", ${label}: ${count} issues, ${percent} percent);
progress.append(bar);
row.append(header, progress);
container.append(row);
}
}
async function refreshDashboard() {
const pf = document.getElementById("project-filter");
const pid = pf ? pf.value : "";
const pq = pid ? &project_id=${pid} : "";
const [stats, openData, inProgData] = await Promise.all([
apiRequest(/api/stats?${pq.slice(1)}),
apiRequest(/api/issues?status=open&limit=6${pq}),
apiRequest(/api/issues?status=in_progress&limit=6${pq}),
]);
document.getElementById("kpi-total").textContent = stats.total;
document.getElementById("kpi-open").textContent = stats.by_status.open ?? 0;
document.getElementById("kpi-progress").textContent = stats.by_status.in_progress ?? 0;
document.getElementById("kpi-closed").textContent = (stats.by_status.resolved ?? 0) + (stats.by_status.closed ?? 0);
renderBars("chart-status", stats.by_status);
renderBars("chart-category", stats.by_category);
renderBars("chart-priority", stats.by_priority);
const rank = { critical: 0, high: 1, medium: 2, low: 3 };
const urgent = [...openData.items, ...inProgData.items].sort((a, b) => (rank[a.priority] ?? 9) - (rank[b.priority] ?? 9)).slice(0, 6);
const tbody = document.getElementById("urgent-issues");
tbody.replaceChildren();
if (urgent.length === 0) {
const tr = createElement("tr");
const td = createElement("td", { className: "text-center text-body-secondary py-3", text: "Nothing urgent right now." });
td.colSpan = 5;
tr.append(td);
tbody.append(tr);
return;
}
for (const issue of urgent) {
const tr = createElement("tr");
const titleCell = createElement("td");
const link = createElement("a", { className: "fw-medium text-decoration-none", text: issue.title });
link.href = /issues/${issue.id};
titleCell.append(link);
const prioCell = createElement("td");
prioCell.append(createElement("span", { className: badge badge-priority-${issue.priority}, text: issue.priority }));
const statCell = createElement("td");
statCell.append(createElement("span", { className: badge badge-status-${issue.status}, text: issue.status.replace("_", " ") }));
tr.append(createElement("td", { className: "text-body-secondary", text: #${issue.id} }), titleCell, createElement("td", { text: PRJ-${issue.project_id} }), prioCell, statCell);
tbody.append(tr);
}
}
const pf = document.getElementById("project-filter");
if (pf) pf.addEventListener("change", refreshDashboard);
refreshDashboard();
