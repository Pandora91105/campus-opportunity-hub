function buatKartu(item) {
  const kartu = document.createElement(item.url ? "a" : "div");
  if (item.url) kartu.href = item.url;
  kartu.className = "kartu";
  kartu.innerHTML = `
    <div class="gambar">
      <span class="lekuk"></span>
      <span class="panah" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7M8 7h9v9"/></svg>
      </span>
    </div>
    <div class="baris"><h3></h3><span class="dibuka"></span></div>
    <p></p>`;
  kartu.querySelector("h3").textContent = item.title;
  kartu.querySelector(".dibuka").textContent = `● ${item.status}`;
  kartu.querySelector("p").textContent = item.description;
  if (item.image) {
    const img = document.createElement("img");
    img.alt = "";
    img.referrerPolicy = "no-referrer";
    img.src = item.image;
    img.onerror = () => img.remove();
    kartu.querySelector(".gambar").prepend(img);
  }
  return kartu;
}

document.querySelectorAll(".bagian").forEach(async (bagian) => {
  const wadah = bagian.querySelector(".tiga");
  try {
    const params = new URLSearchParams({ category: bagian.dataset.kategori });
    const response = await fetch(`/api/opportunities?${params}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const items = await response.json();
    wadah.replaceChildren(...items.slice(0, 3).map(buatKartu));
    if (!items.length) wadah.textContent = "Belum ada kegiatan.";
  } catch (error) {
    wadah.textContent = "Gagal memuat data.";
  }
});
