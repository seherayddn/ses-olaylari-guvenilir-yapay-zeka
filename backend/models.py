from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id = Column(Integer, primary_key=True, index=True)
    ad_soyad = Column(String(120), nullable=False)
    eposta = Column(String(150), unique=True, index=True, nullable=False)
    sifre_hash = Column(String(255), nullable=False)
    olusturma_tarihi = Column(DateTime, default=utc_now)

    ses_kayitlari = relationship("SesKaydi", back_populates="kullanici")
    raporlar = relationship("RaporGecmisi", back_populates="kullanici")


class SesKaydi(Base):
    __tablename__ = "ses_kayitlari"

    id = Column(Integer, primary_key=True, index=True)
    kullanici_id = Column(Integer, ForeignKey("kullanicilar.id"), nullable=False)
    dosya_adi = Column(String(255), nullable=False)
    dosya_yolu = Column(String(500), nullable=False)
    sure_sn = Column(Float, nullable=True)
    ornekleme_hizi = Column(Integer, nullable=True)
    yukleme_tarihi = Column(DateTime, default=utc_now)

    kullanici = relationship("Kullanici", back_populates="ses_kayitlari")
    analizler = relationship("AnalizSonucu", back_populates="ses_kaydi")


class ModelBilgisi(Base):
    __tablename__ = "modeller"

    id = Column(Integer, primary_key=True, index=True)
    model_adi = Column(String(120), unique=True, nullable=False)
    versiyon = Column(String(50), nullable=False)
    tur = Column(String(50), nullable=False)  # baseline / onerilen
    aciklama = Column(Text, nullable=True)

    analizler = relationship("AnalizSonucu", back_populates="model")


class AnalizSonucu(Base):
    __tablename__ = "analiz_sonuclari"

    id = Column(Integer, primary_key=True, index=True)
    ses_kaydi_id = Column(Integer, ForeignKey("ses_kayitlari.id"), nullable=False)
    model_id = Column(Integer, ForeignKey("modeller.id"), nullable=False)
    genel_guven_skoru = Column(Float, nullable=True)
    durum = Column(String(50), default="tamamlandi")
    olusturma_tarihi = Column(DateTime, default=utc_now)

    ses_kaydi = relationship("SesKaydi", back_populates="analizler")
    model = relationship("ModelBilgisi", back_populates="analizler")
    zaman_damgalari = relationship("OlayZamanDamgasi", back_populates="analiz")
    iddialar = relationship("AiIddiasi", back_populates="analiz")
    raporlar = relationship("RaporGecmisi", back_populates="analiz")


class OlayZamanDamgasi(Base):
    __tablename__ = "olay_zaman_damgalari"

    id = Column(Integer, primary_key=True, index=True)
    analiz_id = Column(Integer, ForeignKey("analiz_sonuclari.id"), nullable=False)
    olay_etiketi = Column(String(120), nullable=False)
    baslangic_sn = Column(Float, nullable=False)
    bitis_sn = Column(Float, nullable=False)
    guven_skoru = Column(Float, nullable=False)

    analiz = relationship("AnalizSonucu", back_populates="zaman_damgalari")


class AiIddiasi(Base):
    __tablename__ = "ai_iddialari"

    id = Column(Integer, primary_key=True, index=True)
    analiz_id = Column(Integer, ForeignKey("analiz_sonuclari.id"), nullable=False)
    soru_metni = Column(Text, nullable=False)
    iddia_metni = Column(Text, nullable=False)
    model_cevabi = Column(String(100), nullable=False)

    analiz = relationship("AnalizSonucu", back_populates="iddialar")
    degerlendirme = relationship("KanitDegerlendirmesi", back_populates="iddia", uselist=False)


class KanitDegerlendirmesi(Base):
    __tablename__ = "kanit_degerlendirmeleri"

    id = Column(Integer, primary_key=True, index=True)
    iddia_id = Column(Integer, ForeignKey("ai_iddialari.id"), unique=True, nullable=False)
    durum = Column(String(50), nullable=False)  # desteklenen / desteklenmeyen / belirsiz
    kanit_skoru = Column(Float, nullable=False)
    kacinma_karari = Column(Boolean, default=False)
    aciklama = Column(Text, nullable=True)

    iddia = relationship("AiIddiasi", back_populates="degerlendirme")


class RaporGecmisi(Base):
    __tablename__ = "rapor_gecmisi"

    id = Column(Integer, primary_key=True, index=True)
    analiz_id = Column(Integer, ForeignKey("analiz_sonuclari.id"), nullable=False)
    kullanici_id = Column(Integer, ForeignKey("kullanicilar.id"), nullable=False)
    format = Column(String(20), default="JSON")
    olusturma_tarihi = Column(DateTime, default=utc_now)

    analiz = relationship("AnalizSonucu", back_populates="raporlar")
    kullanici = relationship("Kullanici", back_populates="raporlar")
