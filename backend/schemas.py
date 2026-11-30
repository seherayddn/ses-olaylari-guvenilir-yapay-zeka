from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class KullaniciKayit(BaseModel):
    ad_soyad: str
    eposta: EmailStr
    sifre: str


class KullaniciGiris(BaseModel):
    eposta: EmailStr
    sifre: str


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
    ses_kaydi_id: int
    model_id: int
    soru_metni: str


class AnalizCevap(BaseModel):
    id: int
    ses_kaydi_id: int
    model_id: int
    genel_guven_skoru: Optional[float] = None
    durum: str
    soru_metni: Optional[str] = None
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}

