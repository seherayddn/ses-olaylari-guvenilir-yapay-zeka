import os
import tempfile
import unittest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.main import app, ModelBilgisi

SAMPLE_AUDIO = os.path.join("data", "raw", "audio_files", "00214 supermarket entrance 1.wav")


class TestIdorIsolation(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            connect_args={"check_same_thread": False},
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)

        db = self.SessionLocal()
        try:
            if not db.query(ModelBilgisi).first():
                db.add(ModelBilgisi(model_adi="CLAP-Test", versiyon="1.0", tur="zero-shot", aciklama="Test modeli"))
                db.commit()
            self.model_id = db.query(ModelBilgisi).first().id
        finally:
            db.close()

        def override_get_db():
            s = self.SessionLocal()
            try:
                yield s
            finally:
                s.close()

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass

    def _register_and_login(self, ad: str, eposta: str, sifre: str) -> str:
        r = self.client.post("/auth/register", json={"ad_soyad": ad, "eposta": eposta, "sifre": sifre})
        self.assertIn(r.status_code, (200, 201))
        g = self.client.post("/auth/login", json={"eposta": eposta, "sifre": sifre})
        if g.status_code == 422:
            g = self.client.post("/auth/login", data={"username": eposta, "password": sifre})
        self.assertEqual(g.status_code, 200)
        return g.json()["access_token"]

    def test_other_user_cannot_delete_or_analyze_foreign_audio(self):
        self.assertTrue(os.path.exists(SAMPLE_AUDIO), f"Ornek ses bulunamadi: {SAMPLE_AUDIO}")
        tok_a = self._register_and_login("Kullanici A", "a@example.com", "Sifre123!")
        tok_b = self._register_and_login("Kullanici B", "b@example.com", "Sifre123!")

        with open(SAMPLE_AUDIO, "rb") as f:
            up = self.client.post(
                "/audios/upload",
                headers={"Authorization": f"Bearer {tok_a}"},
                files={"dosya": ("00214 supermarket entrance 1.wav", f, "audio/wav")},
            )
        self.assertEqual(up.status_code, 201)
        audio_id = up.json()["id"]

        b_list = self.client.get("/audios", headers={"Authorization": f"Bearer {tok_b}"})
        self.assertEqual(b_list.status_code, 200)
        self.assertEqual(b_list.json(), [])

        b_del = self.client.delete(f"/audios/{audio_id}", headers={"Authorization": f"Bearer {tok_b}"})
        self.assertEqual(b_del.status_code, 404)

        b_ana = self.client.post(
            "/analyses",
            headers={"Authorization": f"Bearer {tok_b}"},
            json={"ses_kaydi_id": audio_id, "model_id": self.model_id, "soru_metni": "Kapı sesi var"},
        )
        self.assertEqual(b_ana.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
