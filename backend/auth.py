import os
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Kullanici

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "varsayilan_gizli_anahtar")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def sifre_hashle(sifre: str) -> str:
    return bcrypt.hashpw(sifre.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def sifre_dogrula(duz_sifre: str, hashli_sifre: str) -> bool:
    return bcrypt.checkpw(duz_sifre.encode("utf-8"), hashli_sifre.encode("utf-8"))


def token_olustur(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def aktif_kullanici_getir(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Kullanici:
    hata = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Geçersiz veya süresi dolmuş kimlik bilgisi.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        eposta: str = payload.get("sub")
        if not eposta:
            raise hata
    except jwt.PyJWTError:
        raise hata

    kullanici = db.query(Kullanici).filter(Kullanici.eposta == eposta).first()
    if not kullanici:
        raise hata
    return kullanici
