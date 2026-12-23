import json
from pathlib import Path

from flask import Flask, jsonify, request

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "opportunities.json"

app = Flask(__name__, static_folder=str(BASE.parent / "frontend"), static_url_path="")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/api/categories")
def categories():
    return jsonify(sorted({item["category"] for item in load()}))


@app.get("/api/opportunities")
def opportunities():
    q = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    items = [
        item for item in load()
        if q in (item["title"] + " " + item["description"]).lower()
        and (not category or item["category"] == category)
    ]
    return jsonify(items)


@app.get("/api/opportunities/<int:item_id>")
def opportunity(item_id):
    for item in load():
        if item["id"] == item_id:
            return jsonify(item)
    return jsonify({"error": "Peluang tidak ditemukan"}), 404


if __name__ == "__main__":
    app.run(debug=True)
