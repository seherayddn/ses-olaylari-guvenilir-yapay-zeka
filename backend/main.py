from backend.logging_config import get_logger

logger = get_logger(__name__)

from backend.ai_service import iddia_degerlendir, ses_ozellikleri_cikar

import os
import shutil
import uuid
from typing import List
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text as _t
from sqlalchemy.orm import Session

from backend.database import get_db, SessionLocal
from backend.models import Kullanici, SesKaydi, ModelBilgisi, AnalizSonucu, AiIddiasi, KanitDegerlendirmesi
from backend.schemas import (
    KullaniciKayit,
    KullaniciCevap,
    TokenCevap,
    ModelCevap,
    SesKaydiCevap,
    AnalizOlustur,
    AnalizCevap,
)
from backend.auth import sifre_hashle, sifre_dogrula, token_olustur, aktif_kullanici_getir

load_dotenv()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
MAX_AUDIO_SIZE_MB = int(os.getenv("MAX_AUDIO_SIZE_MB", "25"))
ALLOWED_EXT = {".wav", ".mp3", ".flac", ".ogg"}

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Ses Olayları Güvenilir Yapay Zekâ API",
    description="Ses olaylarının zamansal analizi, halüsinasyon tespiti ve kanıt değerlendirme sistemi backend API'si.",
    version="0.6.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def varsayilan_modelleri_ekle():
    """Sistem a??l???nda Baseline ve ?nerilen model kay?tlar?n? veritaban?na ekler."""
    db = SessionLocal()
    try:
        if db.query(ModelBilgisi).count() == 0:
            db.add_all([
                ModelBilgisi(
                    model_adi="Baseline (MFCC + TF-IDF + LogReg)",
                    versiyon="v1.0",
                    tur="baseline",
                    aciklama="Hafta 3 temel referans modeli (Test F1: 0.6002)",
                ),
                ModelBilgisi(
                    model_adi="CLAP + Ka??nma Doğrulama Modeli",
                    versiyon="v0.6",
                    tur="onerilen",
                    aciklama="CLAP benzerli?i, marj ve enerji kontrol? ile halüsinasyon azaltan model",
                ),
            ])
            db.commit()
    finally:
        db.close()


@app.get("/health", tags=["Sistem"])
def saglik_kontrolu():
    return {"durum": "ok", "servis": "ses-olaylari-api", "surum": "0.6.0"}


@app.post("/auth/register", response_model=KullaniciCevap, status_code=status.HTTP_201_CREATED, tags=["Kimlik Doğrulama"])
def kayit_ol(veri: KullaniciKayit, db: Session = Depends(get_db)):
    eposta_norm = veri.eposta.strip().lower()
    mevcut = db.query(Kullanici).filter(Kullanici.eposta == eposta_norm).first()
    if mevcut:
        raise HTTPException(status_code=400, detail="Bu e-posta adresi zaten kay?tl?.")

    yeni = Kullanici(
        ad_soyad=veri.ad_soyad,
        eposta=eposta_norm,
        sifre_hash=sifre_hashle(veri.sifre),
    )
    db.add(yeni)
    db.commit()
    db.refresh(yeni)
    return yeni


@app.post("/auth/login", response_model=TokenCevap, tags=["Kimlik Doğrulama"])
def giris_yap(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    eposta_norm = form_data.username.strip().lower()
    kullanici = db.query(Kullanici).filter(Kullanici.eposta == eposta_norm).first()
    if not kullanici or not sifre_dogrula(form_data.password, kullanici.sifre_hash):
        raise HTTPException(status_code=401, detail="E-posta veya ?ifre hatal?.")

    token = token_olustur({"sub": kullanici.eposta})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/auth/me", response_model=KullaniciCevap, tags=["Kimlik Doğrulama"])
def profil_getir(kullanici: Kullanici = Depends(aktif_kullanici_getir)):
    return kullanici


@app.get("/models", response_model=List[ModelCevap], tags=["Modeller"])
def modelleri_listele(db: Session = Depends(get_db)):
    return db.query(ModelBilgisi).all()


@app.post("/audios/upload", response_model=SesKaydiCevap, status_code=status.HTTP_201_CREATED, tags=["Ses Kayıtları"])
def ses_yukle(
    dosya: UploadFile = File(...),
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    if not dosya.filename:
        raise HTTPException(status_code=400, detail="Ge?erli bir dosya ad? belirtilmelidir.")

    uzanti = os.path.splitext(dosya.filename)[1].lower()
    if uzanti not in ALLOWED_EXT:
        raise HTTPException(
            status_code=400,
            detail=f"Desteklenmeyen dosya bi?imi ({uzanti}). ?zin verilenler: {sorted(ALLOWED_EXT)}",
        )

    benzersiz_ad = f"{uuid.uuid4().hex}{uzanti}"
    kayit_yolu = os.path.join(UPLOAD_DIR, benzersiz_ad)

    try:
        with open(kayit_yolu, "wb") as buffer:
            shutil.copyfileobj(dosya.file, buffer)
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"Dosya diske yaz?lamad?: {exc}")

    boyut_byte = os.path.getsize(kayit_yolu)
    if boyut_byte == 0:
        os.remove(kayit_yolu)
        raise HTTPException(status_code=400, detail="Y?klenen ses dosyas? bo? (0 byte).")

    boyut_mb = boyut_byte / (1024 * 1024)
    if boyut_mb > MAX_AUDIO_SIZE_MB:
        os.remove(kayit_yolu)
        raise HTTPException(status_code=400, detail=f"Dosya boyutu {MAX_AUDIO_SIZE_MB} MB s?n?r?n? a??yor.")

    try:
        ozellik = ses_ozellikleri_cikar(kayit_yolu)
        sure_sn = ozellik.get("sure_sn") if isinstance(ozellik, dict) else None
        ornekleme_hizi = ozellik.get("ornekleme_hizi") if isinstance(ozellik, dict) else None

        yeni_ses = SesKaydi(
            kullanici_id=kullanici.id,
            dosya_adi=dosya.filename,
            dosya_yolu=kayit_yolu.replace(chr(92), chr(47)),
            sure_sn=sure_sn,
            ornekleme_hizi=ornekleme_hizi,
        )
        db.add(yeni_ses)
        db.commit()
        db.refresh(yeni_ses)
        return yeni_ses
    except Exception as exc:
        db.rollback()
        if os.path.exists(kayit_yolu):
            try:
                os.remove(kayit_yolu)
            except OSError:
                pass
        raise HTTPException(status_code=422, detail=f"Ses dosyas? i?lenemedi: {exc}")


@app.get("/audios", response_model=List[SesKaydiCevap], tags=["Ses Kayıtları"])
def sesleri_listele(
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    return db.query(SesKaydi).filter(SesKaydi.kullanici_id == kullanici.id).all()


def _guvenli_ses_sil_islemi(db, ses_obj):
    tables = [r[0] for r in db.execute(_t("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()]
    for tbl in tables:
        if tbl == "ses_kayitlari":
            continue
        cols = [c[1] for c in db.execute(_t(f"PRAGMA table_info({tbl})")).fetchall()]
        if "ses_kaydi_id" in cols:
            db.execute(_t(f"DELETE FROM {tbl} WHERE ses_kaydi_id = :sid"), {"sid": ses_obj.id})
    dosya_yolu = getattr(ses_obj, "dosya_yolu", None)
    db.delete(ses_obj)
    db.commit()
    if dosya_yolu and os.path.exists(dosya_yolu):
        try:
            os.remove(dosya_yolu)
        except OSError:
            pass


@app.delete("/audios/{ses_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Ses Kayıtları"])
def ses_sil(
    ses_id: int,
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    ses = db.query(SesKaydi).filter(SesKaydi.id == ses_id, SesKaydi.kullanici_id == kullanici.id).first()
    if not ses:
        raise HTTPException(status_code=404, detail="Ses kayd? bulunamad?.")
    try:
        _guvenli_ses_sil_islemi(db, ses)
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Silme hatas?: {exc}")


@app.post("/analyses", response_model=AnalizCevap, status_code=status.HTTP_201_CREATED, tags=["Analizler"])
def analiz_baslat(
    veri: AnalizOlustur,
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    ses = db.query(SesKaydi).filter(SesKaydi.id == veri.ses_kaydi_id, SesKaydi.kullanici_id == kullanici.id).first()
    if not ses:
        raise HTTPException(status_code=404, detail="Ses kayd? bulunamad?.")

    model = db.query(ModelBilgisi).filter(ModelBilgisi.id == veri.model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Se?ilen model bulunamad?.")

    dosya_yolu = getattr(ses, "dosya_yolu", None) or getattr(ses, "dosya_adi", "")
    if not dosya_yolu or not os.path.exists(dosya_yolu):
        raise HTTPException(status_code=400, detail="Ses dosyas? sunucuda bulunamad?; kayd? yeniden y?kleyin.")

    try:
        tahmin_durum, guven_skoru, aciklama = iddia_degerlendir(dosya_yolu, veri.soru_metni)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI değerlendirme servisi hatas?: {exc}")

    kacinma = tahmin_durum in ("desteklenmiyor", "belirsiz")

    try:
        analiz = AnalizSonucu(
            ses_kaydi_id=ses.id,
            model_id=model.id,
            genel_guven_skoru=guven_skoru,
            durum=tahmin_durum,
        )
        db.add(analiz)
        db.commit()
        db.refresh(analiz)

        iddia = AiIddiasi(
            analiz_id=analiz.id,
            soru_metni=veri.soru_metni,
            iddia_metni=f"?ddia: {veri.soru_metni} -> Karar: {tahmin_durum} ({aciklama})",
            model_cevabi=tahmin_durum,
        )
        db.add(iddia)
        db.commit()
        db.refresh(iddia)

        degerlendirme = KanitDegerlendirmesi(
            iddia_id=iddia.id,
            durum=tahmin_durum,
            kanit_skoru=guven_skoru,
            kacinma_karari=kacinma,
            aciklama=aciklama,
        )
        db.add(degerlendirme)
        db.commit()

        analiz.soru_metni = veri.soru_metni
        analiz.aciklama = aciklama
        return analiz
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Analiz sonucu veritaban?na kaydedilemedi: {exc}")


@app.get("/analyses", response_model=List[AnalizCevap], tags=["Analizler"])
def analizleri_listele(
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    analizler = (
        db.query(AnalizSonucu)
        .join(SesKaydi)
        .filter(SesKaydi.kullanici_id == kullanici.id)
        .all()
    )
    for a in analizler:
        iddia = db.query(AiIddiasi).filter(AiIddiasi.analiz_id == a.id).first()
        a.soru_metni = iddia.soru_metni if iddia else None
        if iddia:
            kanit = db.query(KanitDegerlendirmesi).filter(KanitDegerlendirmesi.iddia_id == iddia.id).first()
            a.aciklama = kanit.aciklama if kanit else iddia.iddia_metni
    return analizler


@app.get("/audio/{ses_id}/features", tags=["Ses Kayıtları"])
def ses_ozellik_getir(
    ses_id: int,
    kullanici: Kullanici = Depends(aktif_kullanici_getir),
    db: Session = Depends(get_db),
):
    ses = db.query(SesKaydi).filter(SesKaydi.id == ses_id, SesKaydi.kullanici_id == kullanici.id).first()
    if not ses:
        raise HTTPException(status_code=404, detail="Ses kayd? bulunamad?.")
    dosya_yolu = getattr(ses, "dosya_yolu", None) or getattr(ses, "dosya_adi", "")
    if not dosya_yolu or not os.path.exists(dosya_yolu):
        raise HTTPException(status_code=404, detail="Ses dosyas? diskte bulunamad?.")
    try:
        return ses_ozellikleri_cikar(dosya_yolu)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Ses ?zellikleri ??kar?lamad?: {exc}")
