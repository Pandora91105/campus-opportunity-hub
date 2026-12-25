from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from auth import USERS, require_role
from blog import FILE, sekarang
from storage import baca, ubah

bp = Blueprint("admin", __name__, url_prefix="/admin")
LABELS = {"review": "Need to be reviewed", "posted": "Accepted", "rejected": "Rejected"}


@bp.before_request
def admin_only():
    require_role("admin")


def pengirim():
    return {user["id"]: user["email"] for user in baca(USERS) if user["role"] == "rekruter"}


@bp.get("/validasi")
def daftar():
    tab = request.args.get("status", "all")
    if tab != "all" and tab not in LABELS:
        abort(400)
    posts = [p for p in baca(FILE) if p["status"] in LABELS
             and (tab == "all" or p["status"] == tab)]
    posts.sort(key=lambda p: p["diubah"], reverse=True)
    return render_template("validasi.html", posts=posts, tab=tab, labels=LABELS, emails=pengirim())


@bp.get("/validasi/<pid>")
def detail(pid):
    post = next((p for p in baca(FILE) if p["id"] == pid and p["status"] in LABELS), None)
    if not post:
        abort(404)
    return render_template("tinjau.html", post=post, label=LABELS[post["status"]],
                           email=pengirim().get(post["rekruter_id"], "Email tidak tersedia"))


@bp.post("/validasi/<pid>")
def putuskan(pid):
    aksi = request.form.get("aksi")
    catatan = request.form.get("catatan", "").strip()
    if aksi not in ("accept", "reject"):
        abort(400)
    if aksi == "reject" and not 1 <= len(catatan) <= 1000:
        flash("Isi alasan penolakan sepanjang 1–1.000 karakter.", "error")
        return redirect(url_for(".detail", pid=pid), 303)

    def proses(data):
        post = next((p for p in data if p["id"] == pid), None)
        if not post:
            abort(404)
        # Keputusan hanya berlaku untuk versi yang baru saja dibaca admin.
        if post["status"] != "review" or request.form.get("versi") != post["diubah"]:
            return False
        post.update(status="posted" if aksi == "accept" else "rejected",
                    catatan_admin=catatan if aksi == "reject" else "",
                    admin_id=g.user["id"], diubah=sekarang())
        return True

    if not ubah(FILE, proses):
        flash("Lowongan sudah berubah. Periksa versi terbaru sebelum mengambil keputusan.", "error")
    elif aksi == "accept":
        flash("Lowongan diterbitkan di Home dan Blogs.")
    else:
        flash("Lowongan ditolak. Rekruter dapat melihat alasannya di halaman Post.")
    return redirect(url_for(".daftar"), 303)

@bp.post("/validasi/<pid>/delete")
def hapus_lowongan(pid):
    def proses(data):
        post = next(
            (p for p in data if p["id"] == pid),
            None
        )

        if not post:
            abort(404)

        if post["status"] != "posted":
            abort(400)

        if request.form.get("versi") != post["diubah"]:
            return False

        post["status"] = "trash"
        post["diubah"] = sekarang()
        post.pop("admin_id", None)
        post["catatan_admin"] = ""

        return True

    if ubah(FILE, proses):
        flash("Lowongan berhasil dihapus.")
    else:
        flash(
            "Lowongan sudah berubah. Periksa kembali.",
            "error"
        )

    return redirect(url_for(".daftar"), 303)
