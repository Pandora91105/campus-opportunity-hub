# Campus Opportunity Hub

Frontend memakai HTML, CSS, dan JavaScript. Flask merender halaman dan menyediakan API. Aplikasi membaca katalog awal dari JSON dan menambahkan lowongan yang sudah disetujui admin.

## Integrasi dengan fitur lowongan

Rekruter masuk melalui /login untuk memakai editor di /post/baru. Login uji sementara sudah digantikan oleh akun rekruter. Gunakan menu Post untuk melihat draf, memperbaiki lowongan yang ditolak, atau mengirim ulang pengajuan. Admin melihat antrean di /admin/validasi. Gunakan perintah create-admin sekali untuk setiap admin pada masing-masing instalasi.

## Menjalankan di Windows

Setelah melakukan git clone atau mengekstrak ZIP, masuk ke folder proyek. Buka folder yang berisi README ini di VS Code. Gunakan terminal PowerShell dengan Python 3.11 atau lebih baru. Jika perintah python tidak tersedia, gunakan py untuk perintah pertama.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m flask --app app auth create-admin
..\.venv\Scripts\python.exe app.py
```

Perintah create-admin meminta username, email, password minimal 8 karakter, lalu konfirmasi password. Ketika mengetik password di terminal, karakter disembunyikan. Gunakan email yang berbeda untuk tiap akun. Simpan kredensial admin yang kamu buat sendiri.

Buka [halaman masuk](http://127.0.0.1:5000/login). Jika ingin menjalankan lagi dari folder utama, cukup jalankan perintah berikut.

```powershell
.\.venv\Scripts\python.exe backend\app.py
```

Gunakan Ctrl+C di terminal untuk menghentikan server lokal. Jika ingin menambah admin, jalankan lagi perintah create-admin dari folder backend.

## Cara demo

Buka dua profil browser atau satu jendela biasa dan satu jendela InPrivate. Tab dalam profil yang sama berbagi sesi login.

1. Di jendela pertama, buka [Sign Up](http://127.0.0.1:5000/register), pilih Rekruter, isi formulir, dan centang persetujuan privasi. Setelah daftar, masuk dengan email dan password.
2. Di halaman [Post](http://127.0.0.1:5000/post), pilih **+ Buat lowongan**. Masukkan judul, isi, dan kategori. Minat dipisahkan dengan koma. Gunakan pengaturan halaman untuk ringkasan dan URL gambar opsional. Alamat pengirim di halaman admin berasal dari akun rekruter.
3. Pilih **Kirim untuk validasi**. Tombol **Draft** menyimpan tulisan untuk dilanjutkan nanti. Admin hanya menerima lowongan yang dikirim untuk validasi.
4. Di jendela kedua, masuk dengan akun admin. Buka [Post Request](http://127.0.0.1:5000/admin/validasi), pilih tab peninjauan, lalu klik baris lowongan. Admin dapat melihat isi lengkap, gambar, kategori, minat, dan email pengirim.
5. Untuk menguji penolakan, tulis alasan dan pilih **Reject**. Di jendela rekruter, muat ulang **Post** dan buka tab **Rejected**. Pilih **Edit**, perbaiki lowongan, dan kirim ulang. Jika admin membuka versi yang sudah berubah, admin perlu meninjau versi terbaru.
6. Admin memilih **Accept** dan mengonfirmasi. Muat ulang [Home](http://127.0.0.1:5000/) dan [Blogs](http://127.0.0.1:5000/blogs). Klik judul lowongan di Home atau kartu di Blogs untuk membuka detail.
7. Daftarkan akun Mahasiswa untuk mencoba pencarian dan filter. Gunakan menu kanan atas untuk membuka akun atau keluar.

Jika rekruter mengubah lowongan yang sudah terbit, aplikasi menyembunyikannya dari kedua katalog sampai admin menyetujui kembali. Alasan penolakan terlihat di halaman rekruter dan detail admin. Data contoh bawaan tetap tampil di katalog. Daftar admin hanya memuat pengajuan rekruter.

## Halaman dan kode

| Fungsi | Lokasi |
| --- | --- |
| Daftar, masuk, keluar, akun dan peran | backend/auth.py, backend/templates/auth.html, frontend/auth.css |
| Pengelolaan lowongan | backend/blog.py, backend/templates/editor.html, backend/templates/posts.html |
| Daftar dan keputusan admin | backend/admin.py, backend/templates/validasi.html, backend/templates/tinjau.html, frontend/hub.css, frontend/hub.js |
| Publikasi dan filter | backend/app.py, frontend/app.js, frontend/filter.js |
| Pengujian | backend/test_flow.py |

Katalog dapat diakses melalui GET /api/opportunities dengan parameter q, category, type, dan interest. GET /api/opportunities/{id} memberikan detail kartu. GET /api/categories dan GET /api/interests menyediakan pilihan filter. Detail publik tersedia di /blog/{id} untuk lowongan yang disetujui.

## Data lokal dan pengujian

Akun, lowongan, dan kunci sesi lokal dibuat di backend/data saat diperlukan. Simpan folder tersebut secara pribadi. Sertakan hanya opportunities.json ketika membagikan kode sumber. Aplikasi ini dipersiapkan untuk demo lokal dengan penyimpanan JSON. Untuk demo peran yang terpisah, gunakan email berbeda bagi mahasiswa, rekruter, dan admin.

Sign in with Google dan Forgot Password hanya berupa tampilan. Email dan password digunakan untuk masuk. Editor Tiptap memakai koneksi internet untuk memuat modul pemformatan. Jika modul gagal dimuat, kolom isi dasar tetap tersedia.

Untuk menjalankan pengujian dari folder utama proyek, gunakan perintah berikut.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend -p "test_*.py" -v
```

Tes menggunakan data akun dan lowongan sementara. Pengujian mencakup pembatasan akses, pendaftaran admin lewat formulir publik, pengajuan, penolakan beserta catatan, pengiriman ulang, perubahan versi, visibilitas publik, dan filter.
