import os
import shutil
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from backend import ai_service

SAMPLE_AUDIO = os.path.join("data", "raw", "audio_files", "00214 supermarket entrance 1.wav")


class TestClapBenchmark(unittest.TestCase):
    def setUp(self):
        self.assertTrue(os.path.exists(SAMPLE_AUDIO), f"Ornek ses bulunamadi: {SAMPLE_AUDIO}")

    def test_warm_and_concurrent_clap_inference(self):
        t0 = time.perf_counter()
        res1 = ai_service.iddia_degerlendir(SAMPLE_AUDIO, "Süpermarket girişinde kapı sesi var")
        first_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        res2 = ai_service.iddia_degerlendir(SAMPLE_AUDIO, "Süpermarket girişinde kapı sesi var")
        second_ms = (time.perf_counter() - t1) * 1000.0

        queries = [
            "Süpermarket girişinde kapı sesi var",
            "Ortamda insan sesi ve ayak sesi duyuluyor",
            "Sessiz bir kütüphane ortamı",
            "Yüksek motor gürültüsü var",
        ]
        conc_times = []
        conc_results = []

        t_conc = time.perf_counter()
        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = [pool.submit(ai_service.iddia_degerlendir, SAMPLE_AUDIO, q) for q in queries]
            for f in as_completed(futs):
                s = time.perf_counter()
                out = f.result()
                conc_times.append((time.perf_counter() - s) * 1000.0 + ((time.perf_counter() - t_conc) * 0.0))
                conc_results.append(out)
        wall_ms = (time.perf_counter() - t_conc) * 1000.0

        print(
            f"\n[CLAP] Ilk={first_ms:.1f}ms ({res1[0]}, {res1[1]:.3f}), "
            f"Ikinci={second_ms:.1f}ms ({res2[0]}, {res2[1]:.3f}), "
            f"4-Istek-Toplam={wall_ms:.1f}ms"
        )
        self.assertEqual(len(conc_results), len(queries))
        for r in conc_results:
            self.assertIsInstance(r, tuple)
            self.assertEqual(len(r), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
