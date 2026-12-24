import uuid
from urllib.parse import urlsplit
from auth import require_role
from datetime import datetime, timezone
import nh3
from flask import Blueprint, abort, jsonify, render_template, request, g
from storage import baca, ubah

bp = Blueprint("blog", __name__)
FILE = "lowongan.json"
TAGS = {"p", "br", "h1", "h2", "h3", "strong", "em", "u", "s", "ul", "ol", "li",
        "blockquote", "hr", "span", "code", "pre"}

def bersihkan(html):
    return nh3.clean(
        html, tags=TAGS,
        attributes={t: {"style"} for t in ("p", "h1", "h2", "h3", "span")},
        filter_style_properties={"color", "font-size", "font-family", "text-align"})

def sekarang():
    return datetime.now(timezone.utc).isoformat()

def rekruter():
    return require_role("rekruter")

def milik(data, pid, uid):
    for p in data:
        if p["id"] == pid and p["rekruter_id"] == uid:
            return p
    abort(404)

@bp.get("/post")
def daftar():
    uid = rekruter()
    posts = [p for p in baca(FILE) if p["rekruter_id"] == uid]
    posts.sort(key=lambda p: p["diubah"], reverse=True)
    return render_template("posts.html", posts=posts)

@bp.get("/post/baru")
@bp.get("/post/<pid>/edit")
def editor(pid=None):
    uid = rekruter()
    post = milik(baca(FILE), pid, uid) if pid else {}
    if post.get("status") == "trash":
        abort(404)
    kategori = {i["category"] for i in baca("opportunities.json")} | {"Lainnya", post.get("kategori", "Magang")}
    return render_template("editor.html", post=post, categories=sorted(kategori))

@bp.post("/api/post")
@bp.post("/api/post/<pid>")
def simpan(pid=None):
    uid = rekruter()
    d = request.get_json()
    if not isinstance(d, dict) or any(not isinstance(v, str) for v in d.values()):
        return jsonify(error="Data formulir tidak valid."), 400
    thumbnail = d.get("thumbnail", "").strip()
    if thumbnail:
        try:
            url = urlsplit(thumbnail)
            if url.scheme not in ("http", "https") or not url.hostname or url.username:
                raise ValueError
        except ValueError:
            return jsonify(error="Gunakan URL gambar HTTP atau HTTPS."), 400
    kategori = d.get("kategori", "Lainnya").strip() or "Lainnya"
    minat = [m.strip() for m in d.get("minat", "").split(",") if m.strip()]
    if len(kategori) > 50 or len(minat) > 12 or any(len(m) > 50 for m in minat):
        return jsonify(error="Maksimal 12 minat dan 50 karakter per kategori atau minat."), 400
    aksi = d.get("aksi")
    judul = str(d.get("judul", "")).strip()
    isi = bersihkan(str(d.get("isi", "")))
    if len(judul) > 160:
        return jsonify(error="Judul maksimal 160 karakter."), 400
    if aksi not in ("draft", "upload"):
        abort(400)
    if aksi == "upload" and (not judul or not nh3.clean(isi, tags=set()).strip()):
        return jsonify(error="Judul dan isi wajib diisi sebelum upload."), 400

    def proses(data):
        if pid:
            p = milik(data, pid, uid)
            if p["status"] == "trash":
                abort(404)
        else:
            p = {"id": uuid.uuid4().hex, "rekruter_id": uid}
            data.append(p)
        # setiap perubahan menyembunyikan post sampai disetujui lagi
        p.pop("admin_id", None)
        p.update(judul=judul or "Tanpa judul", isi=isi,
                 ringkasan=str(d.get("ringkasan", ""))[:300],
                 thumbnail=thumbnail, kategori=kategori, minat=list(dict.fromkeys(minat)),
                 status="review" if aksi == "upload" else "draft",
                 catatan_admin="", diubah=sekarang())
        return dict(p)

    post = ubah(FILE, proses)
    if aksi == "upload":
        ubah("notifikasi.json", lambda n: n.append({
            "id": uuid.uuid4().hex, "untuk": "admin", "post_id": post["id"],
            "pesan": f'"{post["judul"]}" menunggu validasi',
            "dibaca": False, "waktu": sekarang()}))
    return jsonify(id=post["id"], status=post["status"])

@bp.post("/api/post/<pid>/<aksi>")
def aksi_menu(pid, aksi):
    uid = rekruter()
    d = request.get_json()
    if not isinstance(d, dict) or any(not isinstance(v, str) for v in d.values()):
        return jsonify(error="Data formulir tidak valid."), 400

    def proses(data):
        p = milik(data, pid, uid)
        if aksi == "duplicate":
            data.append({**{k: v for k, v in p.items() if k != "admin_id"}, "id": uuid.uuid4().hex, "status": "draft",
                         "judul": p["judul"] + " (salinan)",
                         "catatan_admin": "", "diubah": sekarang()})
            return
        if aksi == "rename":
            judul = str(d.get("judul", "")).strip()
            if not judul or len(judul) > 160 or p["status"] == "trash":
                abort(400)
            p.update(judul=judul, status="draft")
        elif aksi == "delete":
            p["status"] = "trash"
        elif aksi == "restore" and p["status"] == "trash":
            p["status"] = "draft"
        else:
            abort(400)
        p.pop("admin_id", None)
        p["catatan_admin"] = ""
        p["diubah"] = sekarang()

    ubah(FILE, proses)
    return jsonify(ok=True)

@bp.get("/blog/<pid>")
def lihat(pid):
    for p in baca(FILE):
        if p["id"] == pid and (p["status"] == "posted"
                               or (g.user and p["rekruter_id"] == g.user["id"])):
            return render_template("lihat.html", post=p)
    abort(404)
