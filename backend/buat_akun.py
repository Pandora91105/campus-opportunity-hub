import json
import uuid
from getpass import getpass
from pathlib import Path

from werkzeug.security import generate_password_hash

AKUN = [  # ubah sesuai kebutuhan, email harus huruf kecil
    ("admin", "admin@cappo.test", "admin"),
    ("rekruter1", "rekruter1@cappo.test", "rekruter"),
    ("mahasiswa1", "mahasiswa1@cappo.test", "mahasiswa"),
    ("mahasiswa2", "mahasiswa2@cappo.test", "mahasiswa"),
]

users = []
for username, email, role in AKUN:
    password = getpass(f"Password untuk {username} (min. 8 karakter): ")
    while len(password) < 8:
        password = getpass("Terlalu pendek, ulangi: ")
    users.append(dict(id=uuid.uuid4().hex, username=username, email=email,
                      role=role, password_hash=generate_password_hash(password)))

Path(__file__).with_name("akun_awal.json").write_text(
    json.dumps(users, indent=2), encoding="utf-8")
print("akun_awal.json berhasil dibuat.")