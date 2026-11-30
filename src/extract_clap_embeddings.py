import os
import time
import numpy as np
import pandas as pd
import librosa
import torch
from transformers import ClapModel, ClapProcessor

SPLITS_DIR = os.path.join("data", "splits")
PROC_DIR = os.path.join("data", "processed")
OUT_PATH = os.path.join(PROC_DIR, "clap_embeddings.npz")
MODEL_NAME = "laion/clap-htsat-unfused"


def to_tensor(out):
    if isinstance(out, torch.Tensor):
        return out
    if hasattr(out, "pooler_output") and out.pooler_output is not None:
        return out.pooler_output
    return out[0]


def main():
    os.makedirs(PROC_DIR, exist_ok=True)
    if os.path.exists(OUT_PATH):
        print(f"CLAP öznitelikleri zaten mevcut: {OUT_PATH}")
        return

    dfs = [pd.read_csv(os.path.join(SPLITS_DIR, f"{s}.csv")) for s in ("train", "val", "test")]
    all_df = pd.concat(dfs, ignore_index=True)

    unique_audios = all_df[["file_name", "audio_path"]].drop_duplicates().reset_index(drop=True)
    unique_questions = all_df["QuestionText"].fillna("").drop_duplicates().tolist()

    print(f"Model yükleniyor: {MODEL_NAME}")
    processor = ClapProcessor.from_pretrained(MODEL_NAME)
    model = ClapModel.from_pretrained(MODEL_NAME)
    model.eval()

    # 1. Metin (Soru) Embedding'leri
    print(f"\nBenzersiz soru sayısı: {len(unique_questions)} — Metin vektörleri çıkarılıyor...")
    text_embs = []
    batch_size = 64
    with torch.no_grad():
        for i in range(0, len(unique_questions), batch_size):
            batch_q = unique_questions[i : i + batch_size]
            inputs = processor(text=batch_q, return_tensors="pt", padding=True, truncation=True)
            emb = to_tensor(model.get_text_features(**inputs))
            emb = emb / emb.norm(dim=-1, keepdim=True)
            text_embs.append(emb.cpu().numpy().astype(np.float32))
    text_embs = np.vstack(text_embs)
    print(f"Metin vektörleri tamamlandı: {text_embs.shape}")

    # 2. Ses Embedding'leri
    print(f"\nBenzersiz ses sayısı: {len(unique_audios)} — Ses vektörleri çıkarılıyor...")
    audio_names = unique_audios["file_name"].tolist()
    audio_paths = unique_audios["audio_path"].tolist()
    audio_embs = []
    audio_batch = 16
    t0 = time.time()

    with torch.no_grad():
        for i in range(0, len(audio_paths), audio_batch):
            batch_paths = audio_paths[i : i + audio_batch]
            waves = []
            for p in batch_paths:
                y, _ = librosa.load(p, sr=48000, mono=True, duration=15.0)
                waves.append(y)
            inputs = processor(audio=waves, sampling_rate=48000, return_tensors="pt", padding=True)
            emb = to_tensor(model.get_audio_features(**inputs))
            emb = emb / emb.norm(dim=-1, keepdim=True)
            audio_embs.append(emb.cpu().numpy().astype(np.float32))

            done = min(i + audio_batch, len(audio_paths))
            if done % 160 == 0 or done == len(audio_paths):
                elapsed = time.time() - t0
                print(f"İşlenen ses: {done}/{len(audio_paths)} ({elapsed:.1f} sn)")

    audio_embs = np.vstack(audio_embs)
    np.savez_compressed(
        OUT_PATH,
        audio_names=np.array(audio_names, dtype=object),
        audio_embs=audio_embs,
        questions=np.array(unique_questions, dtype=object),
        text_embs=text_embs,
    )
    print(f"\nBaşarıyla kaydedildi: {OUT_PATH} | Ses: {audio_embs.shape} | Metin: {text_embs.shape}")


if __name__ == "__main__":
    main()
