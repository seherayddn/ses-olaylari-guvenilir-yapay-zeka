from backend.ai_service import iddia_degerlendir, ses_ozellikleri_cikar


import os


import shutil


import uuid


from typing import List


from dotenv import load_dotenv


from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status


from fastapi.middleware.cors import CORSMiddleware


from fastapi.security import OAuth2PasswordRequestForm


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


    version="0.4.0",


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


    """Sistem açılışında Baseline ve Önerilen model kayıtlarını veritabanına ekler."""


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


                    model_adi="Kanıta Dayalı Zamansal Model",


                    versiyon="v0.1",


                    tur="onerilen",


                    aciklama="Zamansal olay tespiti ve kanıt eşleştirme modeli",


                ),


            ])


            db.commit()


    finally:


        db.close()








# --- SAĞLIK KONTROLÜ ---


@app.get("/health", tags=["Sistem"])


def saglik_kontrolu():


    return {"durum": "ok", "servis": "ses-olaylari-api"}








# --- KİMLİK DOĞRULAMA (AUTH) ---


@app.post("/auth/register", response_model=KullaniciCevap, status_code=status.HTTP_201_CREATED, tags=["Kimlik Doğrulama"])


def kayit_ol(veri: KullaniciKayit, db: Session = Depends(get_db)):


    mevcut = db.query(Kullanici).filter(Kullanici.eposta == veri.eposta).first()


    if mevcut:


        raise HTTPException(status_code=400, detail="Bu e-posta adresi zaten kayıtlı.")





    yeni = Kullanici(


        ad_soyad=veri.ad_soyad,


        eposta=veri.eposta,


        sifre_hash=sifre_hashle(veri.sifre),


    )


    db.add(yeni)


    db.commit()


    db.refresh(yeni)


    return yeni








@app.post("/auth/login", response_model=TokenCevap, tags=["Kimlik Doğrulama"])


def giris_yap(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):


    kullanici = db.query(Kullanici).filter(Kullanici.eposta == form_data.username).first()


    if not kullanici or not sifre_dogrula(form_data.password, kullanici.sifre_hash):


        raise HTTPException(status_code=401, detail="E-posta veya şifre hatalı.")





    token = token_olustur({"sub": kullanici.eposta})


    return {"access_token": token, "token_type": "bearer"}








@app.get("/auth/me", response_model=KullaniciCevap, tags=["Kimlik Doğrulama"])


def profil_getir(kullanici: Kullanici = Depends(aktif_kullanici_getir)):


    return kullanici








# --- MODELLER ---


@app.get("/models", response_model=List[ModelCevap], tags=["Modeller"])


def modelleri_listele(db: Session = Depends(get_db)):


    return db.query(ModelBilgisi).all()








# --- SES KAYITLARI ---


@app.post("/audios/upload", response_model=SesKaydiCevap, status_code=status.HTTP_201_CREATED, tags=["Ses Kayıtları"])


def ses_yukle(


    dosya: UploadFile = File(...),


    kullanici: Kullanici = Depends(aktif_kullanici_getir),


    db: Session = Depends(get_db),


):


    uzanti = os.path.splitext(dosya.filename)[1].lower()


    if uzanti not in ALLOWED_EXT:


        raise HTTPException(status_code=400, detail=f"Desteklenmeyen dosya biçimi. İzin verilenler: {ALLOWED_EXT}")





    benzersiz_ad = f"{uuid.uuid4().hex}{uzanti}"


    kayit_yolu = os.path.join(UPLOAD_DIR, benzersiz_ad)





    with open(kayit_yolu, "wb") as buffer:


        shutil.copyfileobj(dosya.file, buffer)





    boyut_mb = os.path.getsize(kayit_yolu) / (1024 * 1024)


    if boyut_mb > MAX_AUDIO_SIZE_MB:


        os.remove(kayit_yolu)


        raise HTTPException(status_code=400, detail=f"Dosya boyutu {MAX_AUDIO_SIZE_MB} MB sınırını aşıyor.")





    yeni_ses = SesKaydi(


        kullanici_id=kullanici.id,


        dosya_adi=dosya.filename,


        dosya_yolu=kayit_yolu.replace("\\", "/"),


    )


    db.add(yeni_ses)


    db.commit()


    db.refresh(yeni_ses)


    return yeni_ses








@app.get("/audios", response_model=List[SesKaydiCevap], tags=["Ses Kayıtları"])


def sesleri_listele(


    kullanici: Kullanici = Depends(aktif_kullanici_getir),


    db: Session = Depends(get_db),


):


    return db.query(SesKaydi).filter(SesKaydi.kullanici_id == kullanici.id).all()








def _guvenli_ses_sil_islemi(db, ses_obj):
    from sqlalchemy import text as _t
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


@app.delete("/audios/{ses_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Ses Kay?tlar?"])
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


        raise HTTPException(status_code=404, detail="Ses kaydı bulunamadı.")





    model = db.query(ModelBilgisi).filter(ModelBilgisi.id == veri.model_id).first()


    if not model:


        raise HTTPException(status_code=404, detail="Seçilen model bulunamadı.")





    dosya_yolu = getattr(ses, "dosya_yolu", None) or getattr(ses, "dosya_adi", "")


    tahmin_durum, guven_skoru, _ = iddia_degerlendir(dosya_yolu, veri.soru_metni)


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


        iddia_metni="AI modeli Hafta 6'da bağlandığında otomatik üretilecektir.",


        model_cevabi="beklemede",


    )


    db.add(iddia)


    db.commit()


    db.refresh(iddia)





    degerlendirme = KanitDegerlendirmesi(


        iddia_id=iddia.id,


        durum="belirsiz",


        kanit_skoru=0.0,


        kacinma_karari=True,


        aciklama="Backend iskelet testi için oluşturulmuş taslak değerlendirme.",


    )


    db.add(degerlendirme)


    db.commit()


    return analiz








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


    return analizler

















@app.get("/audio/{ses_id}/features", tags=["Ses Kay?tlar?"])


def ses_ozellik_getir(


    ses_id: int,


    kullanici: Kullanici = Depends(aktif_kullanici_getir),


    db: Session = Depends(get_db),


):


    ses = db.query(SesKaydi).filter(SesKaydi.id == ses_id, SesKaydi.kullanici_id == kullanici.id).first()


    if not ses:


        raise HTTPException(status_code=404, detail="Ses kayd? bulunamad?.")


    dosya_yolu = getattr(ses, "dosya_yolu", None) or getattr(ses, "dosya_adi", "")


    return ses_ozellikleri_cikar(dosya_yolu)


