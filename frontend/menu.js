document.addEventListener("click", e => {
  document.querySelectorAll("details[open]").forEach(d => {
    if (!d.contains(e.target)) d.open = false;
  });
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape")
    document.querySelectorAll("details[open]").forEach(d => d.open = false);
});