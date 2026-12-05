# Ek Testler, Guvenlik Izolasyonu ve CLAP Performans Notlari

## 1. Kullanici Izolasyonu (IDOR) Testi (`tests/test_idor_isolation.py`)
- Iki ayri kullanici ile test edildi ve gecti (`OK`).
- B kullanicisi, A kullanicisinin yukledigi ses kaydini `/audios` listesinde goremiyor, `/audios/{id}` ile silemiyor (`404`) ve `/analyses` uzerinden analiz baslatamiyor (`404`).

## 2. CLAP Cikarim ve Eszamanli Cagri Testi (`tests/test_clap_benchmark.py`)
- Ornek ses dosyasi (`00214 supermarket entrance 1.wav`) ile olculdu ve gecti (`OK`):
  - **Ilk cagri:** `14997.6 ms` (`destekleniyor`, skor `0.448`)
  - **Ayni cagri (ikinci kez):** `2.3 ms` (`destekleniyor`, skor `0.448`)
  - **4 farkli iddia sorgusu toplam suresi:** `2761.5 ms` (`destekleniyor` ve `belirsiz` durumlari tutarli uretildi)

## 3. Sistem Sinirlari ve Notlar
- Ilk CLAP yuklemesinde model agirliklarinin hazirlanmasi nedeniyle ilk istek daha yavastir; sonraki ayni sorgular hizli doner.
- Mevcut yapida SQLite ve yerel `uploads/` dizini tek sunuculu kullanim icin uygundur; coklu sunucu (multi-worker / multi-instance) ortamlarda paylasimli depolama ve kuyruk yapisi degerlendirilebilir.
