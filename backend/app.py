import json
import os                                                # BARU
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session   # BARU: redirect, session

from blog import bp                                      # BARU

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "opportunities.json"

app = Flask(__name__, static_folder=str(BASE.parent / "frontend"), static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "ganti-saat-deploy")   # BARU
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"            # BARU
app.register_blueprint(bp)                               # BARU


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


@app.get("/")
def home():
    return app.send_static_file("index.html")


# BARU: login sementara, hapus setelah login asli sudah ada
@app.get("/login-tes")
def login_tes():
    if not app.debug:
        return "", 404
    session.update(user_id="rekruter-tes", role="rekruter")
    return redirect("/post")


@app.get("/api/categories")
def categories():
    return jsonify(sorted({item["category"] for item in load()}))


@app.get("/api/opportunities")
def opportunities():
    q = request.args.get("q", "").strip().lower()
    # category = tab, type & interest = checkbox (boleh lebih dari satu)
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
    return render_template("blogs.html")


@app.get("/api/opportunities/<int:item_id>")
def opportunity(item_id):
    for item in load():
        if item["id"] == item_id:
            return jsonify(item)
    return jsonify({"error": "Peluang tidak ditemukan"}), 404


if __name__ == "__main__":
    app.run(debug=True)