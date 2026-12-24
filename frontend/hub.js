document.querySelectorAll(".cover img,.hero-image").forEach(img => {
  if (img.complete && !img.naturalWidth) img.remove();
  else img.addEventListener("error", () => img.remove());
});
const reviewForm = document.querySelector("#keputusan");
if (reviewForm) {
  reviewForm.addEventListener("submit", event => {
    if (event.submitter.value === "accept") {
      if (!confirm("Terbitkan lowongan ini di Home dan Blogs?")) event.preventDefault();
    } else if (!reviewForm.catatan.value.trim()) {
      event.preventDefault();
      reviewForm.catatan.focus();
      reviewForm.catatan.setCustomValidity("Isi alasan penolakan.");
      reviewForm.catatan.reportValidity();
    }
  });
  reviewForm.catatan.oninput = () => reviewForm.catatan.setCustomValidity("");
}
