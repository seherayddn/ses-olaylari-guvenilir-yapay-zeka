import os
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.main import app


class TestStressApi(unittest.TestCase):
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

    def test_concurrent_health_and_models_load(self):
        total_requests = 40
        workers = 8
        latencies = []
        statuses = []

        def _hit(i: int):
            t0 = time.perf_counter()
            path = "/health" if i % 2 == 0 else "/models"
            r = self.client.get(path)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            return r.status_code, dt_ms

        t_start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_hit, i) for i in range(total_requests)]
            for f in as_completed(futs):
                code, ms = f.result()
                statuses.append(code)
                latencies.append(ms)
        total_s = time.perf_counter() - t_start

        ok_count = sum(1 for c in statuses if c == 200)
        avg_ms = sum(latencies) / len(latencies)
        max_ms = max(latencies)
        rps = total_requests / total_s if total_s > 0 else 0.0
        print(f"\n[STRES] Toplam={total_requests}, 200={ok_count}, Ort={avg_ms:.2f}ms, Max={max_ms:.2f}ms, RPS={rps:.1f}")

        self.assertEqual(ok_count, total_requests)
        self.assertLess(avg_ms, 500.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
