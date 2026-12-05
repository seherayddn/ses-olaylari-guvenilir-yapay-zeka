import os
import tempfile
import unittest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.main import app


class TestApiAndDb(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            connect_args={"check_same_thread": False},
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)

        def override_get_db():
            db = self.SessionLocal()
            try:
                yield db
            finally:
                db.close()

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

    def test_health_endpoint(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)

    def test_auth_register_login_and_me(self):
        unauth = self.client.get("/auth/me")
        self.assertIn(unauth.status_code, (401, 403))

        payload = {
            "ad_soyad": "Test Kullanici",
            "eposta": "test@example.com",
            "sifre": "TestPassword123!",
        }
        reg = self.client.post("/auth/register", json=payload)
        self.assertIn(reg.status_code, (200, 201))

        login = self.client.post(
            "/auth/login",
            json={"eposta": "test@example.com", "sifre": "TestPassword123!"},
        )
        if login.status_code == 422:
            login = self.client.post(
                "/auth/login",
                data={"username": "test@example.com", "password": "TestPassword123!"},
            )
        self.assertEqual(login.status_code, 200)
        token = login.json().get("access_token")
        self.assertTrue(token)

        me = self.client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json().get("eposta"), "test@example.com")

    def test_models_and_audios_endpoints(self):
        resp_models = self.client.get("/models")
        self.assertEqual(resp_models.status_code, 200)

        unauth_audios = self.client.get("/audios")
        self.assertIn(unauth_audios.status_code, (401, 403))


if __name__ == "__main__":
    unittest.main(verbosity=2)
