import os
import zipfile
import requests
import pandas as pd
from tqdm import tqdm

RAW_DIR = os.path.join("data", "raw")
ZENODO_API_URL = "https://zenodo.org/api/records/6473207"


def download_file(url: str, dest_path: str) -> None:
    """Dosyayı ilerleme çubuğu (progress bar) ile indirir."""
    if os.path.exists(dest_path):
        print(f"[ATLANDI] Zaten mevcut: {dest_path}")
        return

    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()
    total_size = int(response.headers.get("content-length", 0))

    with open(dest_path, "wb") as f, tqdm(
        desc=os.path.basename(dest_path),
        total=total_size,
        unit="B",
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))


def extract_zip(zip_path: str, extract_to: str) -> None:
    """ZIP dosyasını hedef klasöre çıkarır."""
    print(f"[ÇIKARILIYOR] {os.path.basename(zip_path)}...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_to)
    print(f"[TAMAMLANDI] Çıkarıldı: {extract_to}")


def main() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)
    print("Clotho-AQA resmi Zenodo kaydına bağlanılıyor...")

    resp = requests.get(ZENODO_API_URL, timeout=30)
    resp.raise_for_status()
    files = resp.json().get("files", [])

    if not files:
        raise RuntimeError("Zenodo kaydında indirilecek dosya bulunamadı.")

    for file_info in files:
        filename = file_info["key"]
        download_url = file_info["links"]["self"]
        dest_path = os.path.join(RAW_DIR, filename)

        download_file(download_url, dest_path)

        if filename.endswith(".zip"):
            extract_zip(dest_path, RAW_DIR)

    # İndirilen CSV dosyalarını kontrol et
    print("\n--- VERİ SETİ ÖZETİ ---")
    for fname in sorted(os.listdir(RAW_DIR)):
        if fname.endswith(".csv"):
            df = pd.read_csv(os.path.join(RAW_DIR, fname))
            unique_audio = df["file_name"].nunique() if "file_name" in df.columns else "Bilinmiyor"
            print(f"{fname}: {len(df)} satır | {unique_audio} benzersiz ses dosyası")

    print("\nİşlem başarıyla tamamlandı!")


if __name__ == "__main__":
    main()