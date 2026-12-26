const daftar = document.getElementById("saved-list");
const pesan = document.getElementById("saved-message");

async function tampilkanLowongan() {
  try {
    const response = await fetch("/api/saved");

    if (!response.ok) {
      throw new Error("Gagal memuat lowongan tersimpan.");
    }

    const items = await response.json();

    daftar.replaceChildren();

    if (items.length === 0) {
      pesan.textContent = "Belum ada lowongan tersimpan.";
      return;
    }

    pesan.textContent = "";

    items.forEach(item => {
      const article = document.createElement("article");

      const gambar = document.createElement("img");
      gambar.src = item.image || "/img/hippo_logo.svg";
      gambar.alt = "";

      gambar.onerror = () => {
        gambar.onerror = null;
        gambar.src = "/img/hippo_logo.svg";
      };

      const konten = document.createElement("div");

      const judul = document.createElement("h3");
      judul.textContent = item.title;

      const kategori = document.createElement("p");
      kategori.textContent = item.category;

      const deskripsi = document.createElement("p");
      deskripsi.textContent = item.description;

      const link = document.createElement("a");
      link.textContent = "Lihat Lowongan";
      link.href = item.url || "/blog/" + encodeURIComponent(item.id);

      const hapus = document.createElement("button");
      hapus.type = "button";
      hapus.className = "hapus";
      hapus.textContent = "Hapus";
      hapus.onclick = async () => {
        if (!confirm(`Hapus "${item.title}" dari simpanan?`)) return;
        hapus.disabled = true;
        try {
          const r = await fetch(`/api/saved/${encodeURIComponent(item.id)}`, {
            method: "DELETE",
            headers: { "X-CSRF-Token": document.querySelector("meta[name=csrf]").content }
          });
          if (!r.ok) throw new Error();
          await tampilkanLowongan();
        } catch (e) {
          pesan.textContent = "Gagal menghapus. Muat ulang halaman lalu coba lagi.";
          hapus.disabled = false;
        }
      };

      konten.append(judul, kategori, deskripsi, link, hapus);
      article.append(gambar, konten);
      daftar.appendChild(article);
    });

  } catch (error) {
    pesan.textContent = error.message;
  }
}

tampilkanLowongan();