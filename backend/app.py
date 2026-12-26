import json
from pathlib import Path

import nh3
from flask import Flask, abort, g, jsonify, redirect, render_template, request

import admin
import auth
import blog
from storage import baca, ubah

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "opportunities.json"
SAVED_FILE = "saved.json"

app = Flask(__name__, static_folder=str(BASE.parent / "frontend"), static_url_path="")
app.config.update(SECRET_KEY=auth.session_key(), SESSION_COOKIE_SAMESITE="Lax",
                  MAX_CONTENT_LENGTH=2_000_000)
app.register_blueprint(auth.bp)
app.register_blueprint(blog.bp)
app.register_blueprint(admin.bp)


def load():
    items = json.loads(DATA.read_text(encoding="utf-8"))
    for item in items:
        item["url"] = f"/peluang/{item['id']}"
    published = [p for p in baca(blog.FILE) if p["status"] == "posted"]
    published.sort(key=lambda p: p["diubah"], reverse=True)
    # Hanya kolom publik yang boleh dikirim ke katalog.
    return [{
        "id": p["id"], "title": p["judul"], "category": p.get("kategori") or "Lainnya",
        "description": p["ringkasan"] or nh3.clean(p["isi"], tags=set())[:240],
        "interests": p.get("minat", []), "image": p.get("thumbnail", ""),
        "status": "Dibuka", "url": "/blog/" + p["id"],
    } for p in published] + items


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/account")
def account():
    if not g.user:
        return redirect("/login")
    return render_template("account.html")


@app.get("/index.html")
def index():
    return redirect("/")


@app.get("/peluang/<int:item_id>")
def detail(item_id):
    items = load()
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        abort(404)
    info = item.get("detail", {})
    pilihan = info.get("lainnya")
    if pilihan:
        lainnya = [i for i in items if i["id"] in pilihan]
    else:
        # kategori yang sama didahulukan
        lainnya = sorted((i for i in items if i["id"] != item_id),
                         key=lambda i: i["category"] != item["category"])[:3]
    gambar = item.get("image", "")
    banner = "img/poster/panitia-banner.jpg"
    if item["title"] == "Panitia Trending" and (BASE.parent / "frontend" / banner).exists():
        gambar = banner
    return render_template("detail.html", item=item, info=info, gambar=gambar, lainnya=lainnya)


@app.get("/api/categories")
def categories():
    return jsonify(sorted({item["category"] for item in load()}))


@app.get("/api/opportunities")
def opportunities():
    q = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    types = set(request.args.getlist("type"))
    interests = set(request.args.getlist("interest"))
    items = [
        item for item in load()
        if q in (item["title"] + " " + item["description"]).lower()
        and (not category or item["category"] == category)
        and (not types or item["category"] in types)
        and (not interests or interests & set(item.get("interests", [])))
    ]
    return jsonify(items)


@app.get("/api/interests")
def interests():
    return jsonify(sorted({name for item in load() for name in item.get("interests", [])}))


@app.get("/blogs")
def blogs():
    return render_template("blogs.html", categories=sorted({i["category"] for i in load()}))


@app.get("/api/opportunities/<item_id>")
def opportunity(item_id):
    for item in load():
        if str(item["id"]) == item_id:
            return jsonify(item)
    return jsonify({"error": "Peluang tidak ditemukan"}), 404

@app.post("/api/saved/<item_id>")
def save_opportunity(item_id):
    uid = auth.require_role("mahasiswa")

    item = next(
        (i for i in load() if str(i["id"]) == item_id),
        None
    )

    if not item:
        return jsonify(error="Lowongan tidak ditemukan."), 404

    def proses(data):
        if any(
            s["user_id"] == uid
            and s["opportunity_id"] == item_id
            for s in data
        ):
            return False

        data.append({
            "user_id": uid,
            "opportunity_id": item_id
        })
        return True

    berhasil = ubah(SAVED_FILE, proses)

    if not berhasil:
        return jsonify(
            message="Lowongan sudah tersimpan.",
            saved=True
        )

    return jsonify(
        message="Lowongan berhasil disimpan.",
        saved=True
    ), 201


@app.delete("/api/saved/<item_id>")
def unsave_opportunity(item_id):
    uid = auth.require_role("mahasiswa")

    def proses(data):
        data[:] = [s for s in data
                   if not (s["user_id"] == uid and s["opportunity_id"] == item_id)]

    ubah(SAVED_FILE, proses)
    return jsonify(message="Lowongan dihapus dari simpanan.", saved=False)


@app.get("/api/saved")
def saved_opportunities():
    uid = auth.require_role("mahasiswa")

    saved_ids = {
        s["opportunity_id"]
        for s in baca(SAVED_FILE)
        if s["user_id"] == uid
    }

    items = [
        item for item in load()
        if str(item["id"]) in saved_ids
    ]

    return jsonify(items)

@app.get("/saved")
def saved_page():
    auth.require_role("mahasiswa")
    return render_template("saved.html")

if __name__ == "__main__":
    app.run()
