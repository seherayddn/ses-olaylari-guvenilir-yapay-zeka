from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class KullaniciKayit(BaseModel):
    ad_soyad: str = Field(..., min_length=2, max_length=120)
    eposta: EmailStr
    sifre: str = Field(..., min_length=6, max_length=128)

    @field_validator("ad_soyad")
    @classmethod
    def ad_soyad_temizle(cls, v: str) -> str:
        temiz = v.strip()
        if not temiz:
            raise ValueError("Ad soyad bo? olamaz.")
        return temiz


class KullaniciGiris(BaseModel):
    eposta: EmailStr
    sifre: str = Field(..., min_length=1)


class KullaniciCevap(BaseModel):
    id: int
    ad_soyad: str
    eposta: EmailStr
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}


class TokenCevap(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ModelCevap(BaseModel):
    id: int
    model_adi: str
    versiyon: str
    tur: str
    aciklama: Optional[str] = None

    model_config = {"from_attributes": True}


class SesKaydiCevap(BaseModel):
    id: int
    dosya_adi: str
    sure_sn: Optional[float] = None
    ornekleme_hizi: Optional[int] = None
    yukleme_tarihi: datetime

    model_config = {"from_attributes": True}


class AnalizOlustur(BaseModel):
    ses_kaydi_id: int = Field(..., gt=0)
    model_id: int = Field(..., gt=0)
    soru_metni: str = Field(..., min_length=2, max_length=500)

    @field_validator("soru_metni")
    @classmethod
    def soru_metni_dogrula(cls, v: str) -> str:
        temiz = " ".join(v.strip().split())
        if len(temiz) < 2:
            raise ValueError("?ddia veya soru metni en az 2 karakter olmal?d?r.")
        return temiz


class AnalizCevap(BaseModel):
    id: int
    ses_kaydi_id: int
    model_id: int
    genel_guven_skoru: Optional[float] = None
    durum: str
    soru_metni: Optional[str] = None
    aciklama: Optional[str] = None
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}
