import json, os
from filelock import FileLock

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def baca(nama):
    path = os.path.join(DIR, nama)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def ubah(nama, fungsi):
    os.makedirs(DIR, exist_ok=True)
    path = os.path.join(DIR, nama)
    with FileLock(path + ".lock"):
        data = baca(nama)
        hasil = fungsi(data)
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(path + ".tmp", path)
    return hasil
