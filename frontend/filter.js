const $ = (s) => document.querySelector(s);
const panel = $("#panel");
const cari = $("#cari");
let category = "";
let latest = 0;

async function getJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function checkbox(group, name) {
  const label = document.createElement("label");
  const input = document.createElement("input");
  input.type = "checkbox";
  input.name = group;
  input.value = name;
  label.append(input, name);
  $(`#${group}`).append(label);
}

async function muat() {
  const request = ++latest;
  const params = new URLSearchParams({ category });
  const dipilih = panel.querySelectorAll("input:checked");
  dipilih.forEach((input) => params.append(input.name, input.value));
  $("#jumlah").textContent = dipilih.length ? `(${dipilih.length})` : "";
  try {
    const items = await getJSON(`/api/opportunities?${params}`);
    if (request !== latest) return;
        $("#daftar").replaceChildren(...items.map((item) => {
      const card = document.createElement(item.url ? "a" : "div");
      if (item.url) card.href = item.url;
      card.className = "kartu";
      card.innerHTML = `
        <div class="gambar">
          <span class="lekuk"></span>
          <span class="panah" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M7 17L17 7M8 7h9v9"/>
            </svg>
          </span>
        </div>
        <h2></h2>
        <p></p>`;
      card.querySelector("h2").textContent = item.title;
      card.querySelector("p").textContent = item.description;
      if (item.image) {
        const img = document.createElement("img");
        img.alt = "";
        img.referrerPolicy = "no-referrer";
        img.src = item.image;
        img.onerror = () => img.remove();
        card.querySelector(".gambar").prepend(img);
      }
      return card;
    }));
    $("#pesan").textContent = items.length ? "" : "Tidak ada yang cocok. Kurangi filter.";
  } catch (error) {
    $("#pesan").textContent = "Gagal memuat data. Pastikan backend berjalan.";
  }
}

function saring() {
  const kata = cari.value.toLowerCase();
  panel.querySelectorAll("label").forEach((l) => {
    l.hidden = !l.textContent.toLowerCase().includes(kata);
  });
}

function tutup() {
  panel.hidden = true;
  $("#buka").setAttribute("aria-expanded", "false");
}

$("#buka").onclick = () => {
  panel.hidden = !panel.hidden;
  $("#buka").setAttribute("aria-expanded", String(!panel.hidden));
};
document.addEventListener("click", (e) => { if (!e.target.closest(".filter")) tutup(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") tutup(); });

document.querySelectorAll("[data-panel]").forEach((button) => button.onclick = () => {
  document.querySelectorAll("[data-panel]").forEach((b) => {
    b.classList.toggle("aktif", b === button);
    $(`#${b.dataset.panel}`).hidden = b !== button;
  });
});
$("#tombolCari").onclick = () => {
  cari.hidden = !cari.hidden;
  cari.value = "";
  saring();
  if (!cari.hidden) cari.focus();
};
cari.oninput = saring;
panel.addEventListener("change", muat);
$("#hapusFilter").onclick = () => {
  panel.querySelectorAll("input:checked").forEach((i) => { i.checked = false; });
  muat();
};
document.querySelectorAll("[data-category]").forEach((button) => button.onclick = () => {
  category = button.dataset.category;
  document.querySelectorAll("[data-category]").forEach((b) => b.classList.toggle("aktif", b === button));
  muat();
});

document.querySelectorAll("[data-category]").forEach(b => {
  if (b.dataset.category) checkbox("type", b.dataset.category);
});
getJSON("/api/interests")
  .then((names) => names.forEach((name) => checkbox("interest", name)))
  .catch(console.error);
// tombol "Lihat semua kegiatan" di Home membuka tab yang sesuai
const awal = new URLSearchParams(location.search).get("category");
const tab = [...document.querySelectorAll("[data-category]")].find((b) => b.dataset.category === awal);
if (tab) tab.click();
else muat();
