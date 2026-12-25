
document.querySelectorAll("[data-save-id]").forEach(button => {
  const id = button.dataset.saveId;
  const pesan = document.getElementById("save-message");

  function tandaiTersimpan() {
    button.textContent = "Lowongan Tersimpan";
    button.disabled = true;
  }

  button.onclick = async () => {
    button.disabled = true;

    try {
      const r = await fetch(`/api/saved/${id}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": document.querySelector("meta[name=csrf]").content
        },
        body: JSON.stringify({})
      });

      const hasil = await r.json();

      if (!r.ok) {
        throw new Error(hasil.error || "Gagal menyimpan lowongan.");
      }

      tandaiTersimpan();
      pesan.textContent = hasil.message;

    } catch (e) {
      pesan.textContent = e.message;
      button.disabled = false;
    }
  };

  fetch("/api/saved")
    .then(r => {
      if (!r.ok) throw new Error("Gagal memuat data.");
      return r.json();
    })
    .then(items => {
      if (items.some(item => String(item.id) === id)) {
        tandaiTersimpan();
      }
    })
    .catch(() => {});
});
