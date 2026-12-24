const $ = s => document.querySelector(s);
$("#bukaSetting").onclick = () => $("#setting").hidden = !$("#setting").hidden;
const tombol = document.querySelectorAll("[data-simpan]");
tombol.forEach(b => b.onclick = async () => {
  tombol.forEach(t => t.disabled = true);
  $("#pesan").textContent = "Menyimpan…";
  try {
    const r = await fetch("/api/post" + (window.POST.id ? "/" + window.POST.id : ""), {
      method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": $("meta[name=csrf]").content },
      body: JSON.stringify({ aksi: b.dataset.simpan, judul: $("#judul").value,
        isi: window.bacaIsi ? window.bacaIsi() : $("#editor").innerHTML,
        kategori: $("#kategori").value, minat: $("#minat").value, ringkasan: $("#ringkasan").value,
        thumbnail: $("#thumbnail").value }),
    });
    if (r.status === 403 || !r.headers.get("Content-Type")?.includes("application/json")) {
      throw new Error("Sesi berubah. Buka halaman masuk di tab baru lalu muat ulang editor.");
    }
    const hasil = await r.json();
    if (!r.ok) throw new Error(hasil.error || "Silakan muat ulang editor.");
    if (b.dataset.simpan === "upload") return location.assign("/post");
    window.POST.id = hasil.id;
    history.replaceState(null, "", `/post/${hasil.id}/edit`);
    $("#pesan").textContent = "Draft tersimpan.";
  } catch (e) {
    $("#pesan").textContent = e.message || "Gagal menyimpan, coba lagi.";
  }
  tombol.forEach(t => t.disabled = false);
});
