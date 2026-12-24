"""Uji integrasi menggunakan penyimpanan sementara."""
import tempfile
import unittest
from unittest.mock import patch

import auth
import blog
import storage
from app import app


class FlowTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        data = patch.object(storage, "DIR", temp.name)
        data.start()
        self.addCleanup(data.stop)
        self.public = app.test_client()

    def token(self, client):
        with client.session_transaction() as session:
            return session["csrf"]

    def register(self, client, role):
        client.get("/register")
        return client.post("/register", data=dict(
            csrf=self.token(client), role=role, username=role, email=role+"@example.org",
            password="DemoTest867", confirm_password="DemoTest867", privacy="yes"))

    def sign_in(self, role):
        client = app.test_client()
        if role == "admin":
            auth.create_user("Admin", "admin@example.org", "DemoTest867", "admin")
        else:
            self.assertEqual(self.register(client, role).status_code, 302)
        client.get("/login")
        resp = client.post("/login", data=dict(csrf=self.token(client),
                           email=role+"@example.org", password="DemoTest867"), follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        return client

    def test_akses(self):
        self.assertEqual(self.register(self.public, "admin").status_code, 400)
        self.assertEqual(self.public.get("/login-tes").status_code, 404)
        student = self.sign_in("mahasiswa")
        self.assertEqual(student.get("/post").status_code, 403)
        self.assertEqual(student.get("/admin/validasi").status_code, 403)
        self.assertEqual(student.post("/logout").status_code, 400)
        self.assertEqual(student.post("/logout", data={"csrf": self.token(student)}).status_code, 302)
        self.assertEqual(student.get("/account").status_code, 302)
        self.assertEqual(self.register(self.public, "mahasiswa").status_code, 400)

    def test_validasi(self):
        recruiter = self.sign_in("rekruter")
        admin = self.sign_in("admin")
        self.assertEqual(recruiter.get("/admin/validasi").status_code, 403)
        self.assertEqual(admin.get("/post").status_code, 403)
        headers = {"X-CSRF-Token": self.token(recruiter)}
        body = dict(aksi="upload", judul="Pengajuan untuk pengujian", isi="<p>Isi lengkap</p>",
                    kategori="Seminar", minat="Design, Marketing")
        result = recruiter.post("/api/post", json=body, headers=headers)
        self.assertEqual(result.status_code, 200)
        pid = result.json["id"]
        review = "/admin/validasi/" + pid
        detail = "/blog/" + pid
        catalog = "/api/opportunities/" + pid
        self.assertEqual(self.public.get(detail).status_code, 404)
        self.assertEqual(self.public.get(catalog).status_code, 404)
        self.assertIn("rekruter@example.org", admin.get(review).text)
        self.assertEqual(recruiter.post(review, data={"csrf": self.token(recruiter)}).status_code, 403)
        form = dict(csrf=self.token(admin), versi=storage.baca(blog.FILE)[0]["diubah"])
        admin.post(review, data=dict(form, aksi="reject", catatan="  "))
        self.assertEqual(storage.baca(blog.FILE)[0]["status"], "review")
        admin.post(review, data=dict(form, aksi="reject", catatan="Lengkapi jadwal."))
        self.assertIn("Lengkapi jadwal.", recruiter.get("/post").text)
        self.assertEqual(self.public.get(detail).status_code, 404)

        edit = "/api/post/" + pid
        body["isi"] = "<p>Jadwal sudah diperbaiki.</p>"
        recruiter.post(edit, json=body, headers=headers)
        admin.post(review, data=dict(form, aksi="accept"))
        self.assertEqual(self.public.get(detail).status_code, 404)
        form.update(versi=storage.baca(blog.FILE)[0]["diubah"])
        admin.post(review, data=dict(form, aksi="accept"))
        self.assertIn("Jadwal sudah diperbaiki.", self.public.get(detail).text)
        self.assertEqual(self.public.get(catalog).json["url"], detail)
        self.assertNotIn("rekruter@example.org", self.public.get(catalog).text)
        matches = self.public.get("/api/opportunities?category=Seminar&interest=Design").json
        self.assertIn(pid, [item["id"] for item in matches])
        recruiter.post(edit, json=body, headers=headers)
        self.assertEqual(self.public.get(catalog).status_code, 404)


if __name__ == "__main__":
    unittest.main()
