const search = document.querySelector("#search");
const category = document.querySelector("#category");
const list = document.querySelector("#list");
const message = document.querySelector("#message");
let latest = 0;

async function getJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function add(parent, tag, text, className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.appendChild(element);
  return element;
}

async function loadList() {
  const request = ++latest;
  const params = new URLSearchParams({ q: search.value, category: category.value });
  try {
    const items = await getJSON(`/api/opportunities?${params}`);
    if (request !== latest) return; // abaikan jawaban pencarian lama
    list.replaceChildren();
    message.textContent = items.length ? "" : "Tidak ada hasil. Coba kata kunci lain.";
    for (const item of items) {
      const card = add(list, "article", "", "card");
      const title = add(card, "h2", "");
      if (item.url) add(title, "a", item.title).href = item.url;
      else title.textContent = item.title;
      add(card, "span", item.status, item.status === "Dibuka" ? "status" : "status closed");
      add(card, "p", `${item.category}. ${item.description}`);
    }
  } catch (error) {
    message.textContent = "Gagal memuat data. Pastikan backend sedang berjalan.";
  }
}

async function loadCategories() {
  try {
    for (const name of await getJSON("/api/categories")) category.add(new Option(name, name));
  } catch (error) {
    console.error(error);
  }
}

search.addEventListener("input", loadList);
category.addEventListener("change", loadList);
loadCategories();
loadList();
