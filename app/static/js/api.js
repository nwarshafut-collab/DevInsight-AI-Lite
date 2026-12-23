async function apiRequest(url, { method = "GET", body } = {}) {
const options = { method, headers: { Accept: "application/json" } };
if (body !== undefined) {
options.headers["Content-Type"] = "application/json";
options.body = JSON.stringify(body);
}
const response = await fetch(url, options);
const data = response.status === 204 ? null : await response.json();
if (!response.ok) throw new Error(readableError(data));
return data;
}
function readableError(data) {
if (!data || !data.detail) return "Request failed";
if (typeof data.detail === "string") return data.detail;
if (Array.isArray(data.detail)) return data.detail.map((i) => i.msg || "Invalid value").join("; ");
return "Request failed";
}
function createElement(tag, { className = "", text = "" } = {}) {
const el = document.createElement(tag);
el.className = className;
el.textContent = text;
return el;
}
