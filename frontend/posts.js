const items = [...document.querySelectorAll("article")];
function pilih(tab) {
  let n = 0;
  items.forEach(a => {
    const s = a.dataset.status;
    a.hidden = !(tab === "all" ? s !== "trash" : s === tab);
    if (!a.hidden) n++;
  });
  document.querySelectorAll("[data-tab]").forEach(b =>
    b.classList.toggle("aktif", b.dataset.tab === tab));
  document.getElementById("kosong").hidden = n > 0;
}
document.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => pilih(b.dataset.tab));
pilih("all");

document.querySelectorAll("[data-aksi]").forEach(b => b.onclick = async () => {
  const a = b.closest("article"), aksi = b.dataset.aksi, body = {};
  if (aksi === "copy") {
    const url = `${location.origin}/blog/${a.dataset.id}`;
    // clipboard hanya tersedia di localhost atau HTTPS
    if (navigator.clipboard) await navigator.clipboard.writeText(url);
    else prompt("Salin link ini:", url);
    return;
  }
  if (aksi === "rename") {
    body.judul = prompt("Judul baru (post akan kembali jadi draft):", a.dataset.judul);
    if (!body.judul) return;
  }
  if (aksi === "delete" && !confirm("Pindahkan ke Trash?")) return;
  const r = await fetch(`/api/post/${a.dataset.id}/${aksi}`, {
    method: "POST", headers: {"Content-Type": "application/json", "X-CSRF-Token": document.querySelector("meta[name=csrf]").content},
    body: JSON.stringify(body)});
  r.ok ? location.reload() : alert("Gagal, coba lagi.");
});
