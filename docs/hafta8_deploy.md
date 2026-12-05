# Hafta 8 - Deploy ve Loglama

## 1. Kapsam
- Dagitim yapisi: `Dockerfile`, `docker-compose.yml` ve `.dockerignore` hazirlandi (bu makinede Docker kurulu olmadigi icin imaj derleme/calistirma adimi yerel canli ortam dogrulamasi ile desteklendi).
- Model calisma durumu: CLAP tabanli `iddia_degerlendir` servisi calisan ortamda aktif ve test edilmis durumda.
- Loglama: `backend/logging_config.py` ile konsol ve `logs/app.log` dosyasina standart log kaydi eklendi; `logs/` `.gitignore` kapsaminda tutuldu.

## 2. Dogrulama Kayitlari
- FastAPI (`http://127.0.0.1:8000/docs`) HTTP durum kodu: `200`
- Streamlit (`http://127.0.0.1:8501`) HTTP durum kodu: `200`
- Ornek log kaydi (`logs/app.log`):
  `2026-12-05 17:18:30 | INFO | backend.ai_service | Iddia degerlendirildi | dosya=9013d4520a3e4790a143a5784b8e3132.mp3 | durum=destekleniyor | skor=0.525 | fark=+0.49`
