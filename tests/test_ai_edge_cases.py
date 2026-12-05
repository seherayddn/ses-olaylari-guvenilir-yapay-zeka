import os
import unittest
from backend import ai_service

SAMPLE_AUDIO = os.path.join("data", "raw", "audio_files", "00214 supermarket entrance 1.wav")


class TestAiEdgeCases(unittest.TestCase):
    def setUp(self):
        self.assertTrue(os.path.exists(SAMPLE_AUDIO), f"Ornek ses bulunamadi: {SAMPLE_AUDIO}")

    def test_missing_audio_file_graceful_return(self):
        res = ai_service.iddia_degerlendir("data/raw/audio_files/olmayan_dosya_999.wav", "Ortamda kapı sesi var")
        self.assertIsInstance(res, tuple)
        self.assertEqual(len(res), 3)

    def test_empty_or_punctuation_text(self):
        for bad_text in ["", "   ", "???"]:
            try:
                res = ai_service.iddia_degerlendir(SAMPLE_AUDIO, bad_text)
                self.assertIsInstance(res, tuple)
                self.assertEqual(len(res), 3)
            except Exception as exc:
                self.assertIsInstance(exc, (ValueError, RuntimeError))

    def test_short_and_long_text(self):
        short_res = ai_service.iddia_degerlendir(SAMPLE_AUDIO, "ses")
        self.assertIsInstance(short_res, tuple)
        self.assertEqual(len(short_res), 3)
        self.assertIsInstance(short_res[0], str)
        self.assertIsInstance(short_res[1], float)

        long_text = ("Süpermarket girişinde insan ayak sesleri ve otomatik kapı açılma sesi duyuluyor. " * 12).strip()
        long_res = ai_service.iddia_degerlendir(SAMPLE_AUDIO, long_text)
        self.assertIsInstance(long_res, tuple)
        self.assertEqual(len(long_res), 3)
        self.assertIsInstance(long_res[1], float)

    def test_repeatable_inference(self):
        claim = "Süpermarket girişinde kapı sesi var"
        r1 = ai_service.iddia_degerlendir(SAMPLE_AUDIO, claim)
        r2 = ai_service.iddia_degerlendir(SAMPLE_AUDIO, claim)
        self.assertEqual(r1[0], r2[0])
        self.assertAlmostEqual(r1[1], r2[1], places=4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
