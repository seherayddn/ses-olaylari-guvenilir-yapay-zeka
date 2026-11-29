import os
import glob
import pandas as pd
import soundfile as sf

RAW_DIR = os.path.join("data", "raw")
SPLITS_DIR = os.path.join("data", "splits")


def find_audio_files(root_dir: str) -> dict:
    """data/raw altındaki tüm .wav dosyalarının yollarını bulur."""
    wav_paths = glob.glob(os.path.join(root_dir, "**", "*.wav"), recursive=True)
    return {os.path.basename(p): p for p in wav_paths}


def main() -> None:
    os.makedirs(SPLITS_DIR, exist_ok=True)
    audio_map = find_audio_files(RAW_DIR)
    print(f"Bulunan toplam .wav dosyası: {len(audio_map)}")

    if not audio_map:
        raise RuntimeError("data/raw içinde hiç .wav dosyası bulunamadı!")

    split_files = {
        "train": "clotho_aqa_train.csv",
        "val": "clotho_aqa_val.csv",
        "test": "clotho_aqa_test.csv",
    }

    all_checked = {}
    corrupted = []

    print("\nSes dosyaları süre ve örnekleme hızı açısından kontrol ediliyor...")
    for fname, fpath in audio_map.items():
        try:
            info = sf.info(fpath)
            all_checked[fname] = {
                "audio_path": fpath.replace("\\", "/"),
                "duration_sec": round(info.duration, 2),
                "sample_rate": info.samplerate,
                "channels": info.channels,
            }
        except Exception as e:
            corrupted.append((fname, str(e)))

    print(f"Sağlam ses dosyası: {len(all_checked)} | Bozuk dosya: {len(corrupted)}")

    print("\n--- SABİTLENEN VERİ BÖLÜNMELERİ (data/splits) ---")
    for split_name, csv_name in split_files.items():
        df = pd.read_csv(os.path.join(RAW_DIR, csv_name))
        df["audio_path"] = df["file_name"].map(lambda x: all_checked.get(x, {}).get("audio_path"))
        df["duration_sec"] = df["file_name"].map(lambda x: all_checked.get(x, {}).get("duration_sec"))
        df["sample_rate"] = df["file_name"].map(lambda x: all_checked.get(x, {}).get("sample_rate"))

        before_rows = len(df)
        df_clean = df.dropna(subset=["audio_path"]).reset_index(drop=True)
        out_path = os.path.join(SPLITS_DIR, f"{split_name}.csv")
        df_clean.to_csv(out_path, index=False)

        print(
            f"{split_name.upper():5s} -> {len(df_clean):5d}/{before_rows} satır | "
            f"{df_clean['file_name'].nunique():4d} benzersiz ses | "
            f"Ort. süre: {df_clean['duration_sec'].mean():.2f} sn"
        )

    print("\nVeri bölünmeleri data/splits/ klasörüne başarıyla kaydedildi!")


if __name__ == "__main__":
    main()
