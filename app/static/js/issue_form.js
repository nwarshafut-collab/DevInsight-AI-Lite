const issueForm = document.getElementById("issue-form");
const titleField = document.getElementById("title");
const titleCount = document.getElementById("title-count");
function updateTitleCount() {
if (titleField && titleCount) titleCount.textContent = ${titleField.value.trim().length} of 150.;
}
if (titleField) { titleField.addEventListener("input", updateTitleCount); updateTitleCount(); }
if (issueForm) {
issueForm.addEventListener("submit", (e) => {
if (!issueForm.checkValidity()) {
e.preventDefault();
issueForm.classList.add("was-validated");
issueForm.querySelector(":invalid")?.focus();
}
});
}
