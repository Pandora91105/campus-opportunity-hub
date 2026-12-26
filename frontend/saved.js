document.querySelectorAll("[data-save-id]").forEach(button => {
  const id = button.dataset.saveId;
  const pesan = document.getElementById("save-message");
  const labelAwal = button.textContent.trim();
  let tersimpan = false;

  function tampilkan(nilai) {
    tersimpan = nilai;
    button.textContent = nilai ? "Lowongan Tersimpan" : labelAwal;
    button.title = nilai ? "Klik untuk menghapus dari simpanan" : "";
    button.classList.toggle("tersimpan", nilai);
  }

  button.onclick = async () => {
    button.disabled = true;
    try {
      const r = await fetch(`/api/saved/${id}`, {
        method: tersimpan ? "DELETE" : "POST",
        headers: { "X-CSRF-Token": document.querySelector("meta[name=csrf]").content }
      });
      const hasil = await r.json();
      if (!r.ok) throw new Error(hasil.error || "Gagal memperbarui simpanan.");
      tampilkan(hasil.saved);
      pesan.textContent = hasil.message;
    } catch (e) {
      pesan.textContent = e.message;
    }
    button.disabled = false;
  };

  fetch("/api/saved")
    .then(r => {
      if (!r.ok) throw new Error("Gagal memuat data.");
      return r.json();
    })
    .then(items => tampilkan(items.some(item => String(item.id) === id)))
    .catch(() => {});
});
