import os
import re
import secrets
import uuid
import json
from pathlib import Path

import click
from flask import (Blueprint, abort, g, jsonify, redirect, render_template,
                   request, session)
from werkzeug.security import check_password_hash, generate_password_hash

import storage

bp = Blueprint("auth", __name__)
USERS = "akun.json"

SEED = Path(__file__).with_name("akun_awal.json")


def seed_accounts():
    if not SEED.exists():
        return
    seed = json.loads(SEED.read_text(encoding="utf-8"))

    def insert(users):
        for akun in seed:
            if not any(u["email"] == akun["email"] or
                       u["username"].casefold() == akun["username"].casefold()
                       for u in users):
                users.append(akun)

    storage.ubah(USERS, insert)


bp.record_once(lambda state: seed_accounts())


def session_key():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    folder = Path(storage.DIR)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ".session-key"
    with storage.FileLock(str(path) + ".lock"):
        if not path.exists():
            path.write_text(secrets.token_hex(32), encoding="ascii")
        key = path.read_text(encoding="ascii").strip()
        if not key:
            raise RuntimeError("Kunci sesi kosong. Atur SECRET_KEY.")
        return key


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@bp.app_context_processor
def forms():
    return {"csrf_token": csrf_token}


@bp.before_app_request
def load_user():
    g.user = None
    uid = session.get("user_id")
    if uid:
        g.user = next((u for u in storage.baca(USERS) if u["id"] == uid), None)
        if not g.user:
            session.clear()
    if request.method in ("POST", "DELETE"):
        token = request.headers.get("X-CSRF-Token") or request.form.get("csrf", "")
        if not token or not secrets.compare_digest(token.encode(), session.get("csrf", "").encode()):
            if request.path.startswith("/api/"):
                return jsonify(error="Muat ulang halaman dan masuk kembali."), 400
            abort(400, "Sesi telah berubah. Muat ulang halaman dan coba lagi.")


def require_role(role):
    if not g.user or g.user["role"] != role:
        abort(403)
    return g.user["id"]


def destination():
    return {"admin": "/admin/validasi", "rekruter": "/post", "mahasiswa": "/"}[g.user["role"]]


def create_user(username, email, password, role):
    username = username.strip()
    email = email.strip().lower()
    if not 2 <= len(username) <= 50 or not username.isprintable():
        raise ValueError("Username harus terdiri dari 2–50 karakter.")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email):
        raise ValueError("Masukkan alamat email yang valid.")
    if not 8 <= len(password) <= 128 or not password.strip():
        raise ValueError("Password harus terdiri dari 8–128 karakter.")
    user = dict(id=uuid.uuid4().hex, username=username, email=email, role=role,
                password_hash=generate_password_hash(password))

    def insert(users):
        if any(u["email"] == email for u in users):
            raise ValueError("Email sudah terdaftar. Silakan masuk.")
        if any(u["username"].casefold() == username.casefold() for u in users):
            raise ValueError("Username sudah digunakan.")
        users.append(user)

    storage.ubah(USERS, insert)


@bp.cli.command("create-admin")
@click.option("--username", prompt="Username admin")
@click.option("--email", prompt="Email admin")
@click.password_option(prompt="Password admin")
def create_admin(username, email, password):
    """Buat akun admin secara lokal."""
    try:
        create_user(username, email, password, "admin")
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    click.echo("Akun admin berhasil dibuat. Silakan masuk melalui /login.")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(destination())
    if request.method == "GET":
        return render_template("auth.html", signup=True)
    form = request.form
    try:
        role = form.get("role")
        if role not in ("mahasiswa", "rekruter"):
            raise ValueError("Pilih jenis akun mahasiswa atau rekruter.")
        if form.get("password") != form.get("confirm_password"):
            raise ValueError("Konfirmasi password tidak cocok.")
        if form.get("privacy") != "yes":
            raise ValueError("Centang persetujuan kebijakan privasi.")
        create_user(form.get("username", ""), form.get("email", ""), form.get("password", ""), role)
    except ValueError as error:
        return render_template("auth.html", signup=True, error=str(error)), 400
    return redirect("/login?registered=1")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(destination())
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = next((u for u in storage.baca(USERS) if u["email"] == email), None)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            g.user = user
            return redirect(destination())
        return render_template("auth.html", signup=False, error="Email atau password salah."), 401
    return render_template("auth.html", signup=False)


@bp.post("/logout")
def logout():
    session.clear()
    return redirect("/login")
