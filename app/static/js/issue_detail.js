const statusActions = document.getElementById("status-actions");
const statusError = document.getElementById("status-error");
if (statusActions) {
const issueId = statusActions.dataset.issueId;
statusActions.addEventListener("click", async (e) => {
const btn = e.target.closest("button[data-status]");
if (!btn) return;
if (statusError) statusError.textContent = "";
try {
await apiRequest(/api/issues/${issueId}/status, { method: "POST", body: { status: btn.dataset.status } });
window.location.reload();
} catch (err) {
if (statusError) statusError.textContent = err.message;
}
});
}
const commentForm = document.getElementById("comment-form");
const commentError = document.getElementById("comment-error");
const commentsList = document.getElementById("comments-list");
if (commentForm) {
const issueId = commentForm.dataset.issueId;
commentForm.addEventListener("submit", async (e) => {
e.preventDefault();
if (commentError) commentError.textContent = "";
const authorField = document.getElementById("comment-author");
const bodyField = document.getElementById("comment-body");
try {
const comment = await apiRequest(/api/issues/${issueId}/comments, { method: "POST", body: { author_id: Number(authorField.value), body: bodyField.value } });
document.getElementById("no-comments")?.remove();
const block = createElement("div", { className: "border-top py-2" });
block.append(createElement("div", { className: "small text-body-secondary", text: User #${comment.author_id} }), createElement("div", { text: comment.body }));
commentsList.append(block);
bodyField.value = "";
} catch (err) {
if (commentError) commentError.textContent = err.message;
}
});
}
