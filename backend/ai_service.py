import os
import re
import librosa
import numpy as np
import torch
from transformers import ClapModel, ClapProcessor

from backend.logging_config import get_logger

logger = get_logger(__name__)

_MODEL = None
_PROCESSOR = None
_FEAT_CACHE = {}
_SCORE_CACHE = {}

CLAIM_PROFILES = {
    "insan": {
        "pos": ["human singing vocals in a song", "human voice singing clearly", "person singing lead vocal"],
        "neg": ["pure instrumental music without vocals", "car engine motor noise", "dog barking", "rain falling"],
    },
    "vokal": {
        "pos": ["human singing vocals in a song", "singing voice over instrumental", "lead vocal singing"],
        "neg": ["pure instrumental music without vocals", "car engine motor noise", "dog barking"],
    },
    "konuşma": {
        "pos": ["human speech talking voice", "person speaking words clearly"],
        "neg": ["singing music song", "car engine motor noise", "dog barking"],
    },
    "konusma": {
        "pos": ["human speech talking voice", "person speaking words clearly"],
        "neg": ["singing music song", "car engine motor noise", "dog barking"],
    },
    "müzik": {
        "pos": ["music song melody harmony", "musical piece with instruments and rhythm"],
        "neg": ["car engine motor noise", "dog barking", "rain falling", "wind blowing"],
    },
    "muzik": {
        "pos": ["music song melody harmony", "musical piece with instruments and rhythm"],
        "neg": ["car engine motor noise", "dog barking", "rain falling", "wind blowing"],
    },
    "şarkı": {
        "pos": ["song with singing and music", "vocal singing with musical accompaniment"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "sarki": {
        "pos": ["song with singing and music", "vocal singing with musical accompaniment"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "ritim": {
        "pos": ["rhythm beat drums groove percussion", "steady rhythmic beat in music"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "melodi": {
        "pos": ["melody tune musical phrase", "harmonic melody played on instruments"],
        "neg": ["car engine motor noise", "dog barking", "wind blowing"],
    },
    "gitar": {
        "pos": ["guitar sound in music", "acoustic or electric guitar playing"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "piyano": {
        "pos": ["piano sound in music", "piano melody keys playing"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "davul": {
        "pos": ["drums percussion beat playing", "drum kit rhythm sound"],
        "neg": ["car engine motor noise", "dog barking", "rain falling"],
    },
    "köpek": {
        "pos": ["dog barking loudly", "dog bark sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "kopek": {
        "pos": ["dog barking loudly", "dog bark sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "havlama": {
        "pos": ["dog barking loudly", "dog bark sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "kedi": {
        "pos": ["cat meowing sound", "cat meow"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "motor": {
        "pos": ["car engine motor noise", "vehicle engine running"],
        "neg": ["music song singing", "bird chirping"],
    },
    "araba": {
        "pos": ["car engine traffic noise", "automobile driving"],
        "neg": ["music song singing", "bird chirping"],
    },
    "trafik": {
        "pos": ["street traffic cars noise", "busy road traffic"],
        "neg": ["music song singing", "bird chirping"],
    },
    "yağmur": {
        "pos": ["rain falling on surface", "rain shower sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "yagmur": {
        "pos": ["rain falling on surface", "rain shower sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "kuş": {
        "pos": ["bird chirping singing", "birds singing outdoors"],
        "neg": ["car engine motor noise", "music song singing"],
    },
    "kus": {
        "pos": ["bird chirping singing", "birds singing outdoors"],
        "neg": ["car engine motor noise", "music song singing"],
    },
    "siren": {
        "pos": ["emergency siren alarm wailing", "police or ambulance siren"],
        "neg": ["music song singing", "bird chirping"],
    },
    "alkış": {
        "pos": ["crowd applause clapping", "people clapping hands"],
        "neg": ["car engine motor noise", "rain falling"],
    },
    "alkis": {
        "pos": ["crowd applause clapping", "people clapping hands"],
        "neg": ["car engine motor noise", "rain falling"],
    },
    "rüzgar": {
        "pos": ["wind blowing outdoors", "strong wind sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
    "ruzgar": {
        "pos": ["wind blowing outdoors", "strong wind sound"],
        "neg": ["music song singing", "car engine motor noise"],
    },
}


def _file_sig(dosya_yolu: str):
    abs_p = os.path.abspath(dosya_yolu)
    st = os.stat(abs_p)
    return (abs_p, st.st_size, st.st_mtime_ns)


def _get_clap():
    global _MODEL, _PROCESSOR
    if _MODEL is None:
        model_id = "laion/clap-htsat-unfused"
        _PROCESSOR = ClapProcessor.from_pretrained(model_id)
        _MODEL = ClapModel.from_pretrained(model_id)
        _MODEL.eval()
    return _MODEL, _PROCESSOR


def _build_prompts(text: str):
    low = (text or "").lower().strip()
    pos_list = []
    neg_list = ["completely unrelated background noise"]
    for key, prof in CLAIM_PROFILES.items():
        if key in low:
            for p in prof["pos"]:
                if p not in pos_list:
                    pos_list.append(p)
            for n in prof["neg"]:
                if n not in neg_list:
                    neg_list.append(n)
    if not pos_list:
        pos_list = [low if low else "audio recording"]
    return pos_list[:3], neg_list[:4]


def ses_ozellikleri_cikar(dosya_yolu: str) -> dict:
    if not dosya_yolu or not os.path.exists(dosya_yolu):
        return {
            "sure_sn": 0.0,
            "ornek_hizi": 48000,
            "dalga_formu": [],
            "zaman_ekseni": [],
            "frekans_ozeti": [],
            "segmentler": [],
        }

    sig = _file_sig(dosya_yolu)
    if sig in _FEAT_CACHE:
        return _FEAT_CACHE[sig]

    y, sr = librosa.load(dosya_yolu, sr=22050, mono=True, duration=24.0)
    sure_sn = float(librosa.get_duration(y=y, sr=sr))
    if len(y) == 0 or sure_sn <= 0:
        return {
            "sure_sn": 0.0,
            "ornek_hizi": 48000,
            "dalga_formu": [],
            "zaman_ekseni": [],
            "frekans_ozeti": [],
            "segmentler": [],
        }

    n_pts = min(180, len(y))
    step = max(1, len(y) // n_pts)
    peak = float(np.max(np.abs(y))) or 1.0
    env = np.abs(y[: n_pts * step]).reshape(n_pts, step).max(axis=1) / peak
    t_axis = np.linspace(0.0, sure_sn, num=n_pts)

    hop = 1024
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=2048, hop_length=hop)[0]
    bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr, n_fft=2048, hop_length=hop)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)

    c_std = float(np.std(centroid))
    c_mean = float(np.mean(centroid))
    if c_std > 1e-6:
        c_z = np.clip((centroid - (c_mean - 1.5 * c_std)) / (3.0 * c_std), 0.05, 1.0)
    else:
        c_z = centroid / (float(np.max(centroid)) + 1e-8)

    b_norm = bandwidth / (float(np.max(bandwidth)) + 1e-8)
    freq_curve = np.clip(0.70 * c_z + 0.30 * b_norm, 0.0, 1.0)
    c_pts = np.interp(t_axis, times, freq_curve) if len(times) > 1 else np.zeros(n_pts)

    top_idx = np.argsort(rms)[::-1]
    segmentler = []
    secilen_zamanlar = []
    for idx in top_idx:
        t_center = float(times[idx])
        if all(abs(t_center - prev) > max(1.5, sure_sn * 0.15) for prev in secilen_zamanlar):
            secilen_zamanlar.append(t_center)
            bas = max(0.0, round(t_center - 1.0, 2))
            bit = min(round(sure_sn, 2), round(t_center + 1.0, 2))
            if bit <= bas:
                bit = min(round(sure_sn, 2), round(bas + 0.8, 2))
            norm_energy = float(rms[idx] / (np.max(rms) + 1e-8))
            guven_yuzde = int(np.clip(round(65 + norm_energy * 32), 65, 98))
            hz_val = int(round(float(centroid[idx])))
            segmentler.append({
                "baslangic": bas,
                "bitis": bit,
                "guven_yuzde": guven_yuzde,
                "frekans_hz": hz_val,
                "aciklama": f"{bas:.1f}s - {bit:.1f}s araliginda ~{hz_val} Hz odak frekans ve yuksek enerji saptandi.",
            })
        if len(segmentler) == 2:
            break

    segmentler.sort(key=lambda s: s["baslangic"])
    res = {
        "sure_sn": round(sure_sn, 2),
        "ornek_hizi": 48000,
        "dalga_formu": [round(float(v), 4) for v in env],
        "zaman_ekseni": [round(float(t), 2) for t in t_axis],
        "frekans_ozeti": [round(float(v), 4) for v in c_pts],
        "segmentler": segmentler,
    }
    _FEAT_CACHE[sig] = res
    return res


def iddia_degerlendir(dosya_yolu: str, soru_metni: str) -> tuple[str, float, str]:
    if not dosya_yolu or not os.path.exists(dosya_yolu):
        logger.warning("Ses dosyasi diskte bulunamadi: %s", dosya_yolu)
        return "belirsiz", 0.0, "Ses dosyasi diskte bulunamadi."

    low = (soru_metni or "").lower().strip()
    if not re.search(r"[a-zçğıöşü0-9]", low):
        logger.info("Gecersiz iddia metni belirsiz isaretlendi: %r", soru_metni)
        return "belirsiz", 0.0, "Gecersiz veya sembollerden olusan iddia metni; degerlendirme belirsiz."

    non_music_keys = ("kedi", "köpek", "kopek", "havlama", "motor", "araba", "trafik", "yağmur", "yagmur", "kuş", "kus", "siren", "rüzgar", "ruzgar")
    silence_keys = ("sessiz", "ses olayı yok", "ses olayi yok", "belirgin bir ses", "ses yok")
    is_non_music = any(k in low for k in non_music_keys)
    is_silence_claim = any(k in low for k in silence_keys)

    pos_prompts, neg_prompts = _build_prompts(soru_metni)
    extra_neg = []
    if is_non_music:
        extra_neg = ["music song singing melody", "instrumental music with beat"]
    elif is_silence_claim:
        extra_neg = ["loud music singing voice melody", "active audio with sound events"]
    neg_all = list(dict.fromkeys(neg_prompts + extra_neg))[:5]
    all_prompts = pos_prompts + neg_all
    n_pos = len(pos_prompts)

    cache_key = (*_file_sig(dosya_yolu), low, tuple(all_prompts))
    if cache_key in _SCORE_CACHE:
        return _SCORE_CACHE[cache_key]

    model, processor = _get_clap()
    y_full, _ = librosa.load(dosya_yolu, sr=48000, mono=True, duration=24.0)
    if y_full is None or len(y_full) == 0:
        return "belirsiz", 0.0, "Ses verisi bos okundu."

    rms_val = float(np.sqrt(np.mean(np.square(y_full))))

    win_len = 48000 * 10
    chunks = []
    for start in [0, max(0, (len(y_full) - win_len) // 2)]:
        part = y_full[start:min(len(y_full), start + win_len)]
        if len(part) >= 48000 * 2:
            chunks.append(part)
    if not chunks:
        chunks = [y_full]

    best_pos = -1.0
    best_neg = -1.0
    with torch.no_grad():
        for ch in chunks:
            inputs = processor(text=all_prompts, audio=[ch], sampling_rate=48000, return_tensors="pt", padding=True)
            outputs = model(**inputs)
            a_emb = outputs.audio_embeds
            t_emb = outputs.text_embeds
            a_emb = a_emb / (a_emb.norm(dim=-1, keepdim=True) + 1e-8)
            t_emb = t_emb / (t_emb.norm(dim=-1, keepdim=True) + 1e-8)
            sims = (a_emb @ t_emb.T).squeeze(0)
            p_max = float(sims[:n_pos].max().item())
            n_max = float(sims[n_pos:].max().item()) if len(sims) > n_pos else -1.0
            if p_max > best_pos:
                best_pos = p_max
            if n_max > best_neg:
                best_neg = n_max

    skor = round(best_pos, 3)
    margin = best_pos - best_neg

    if is_silence_claim:
        if rms_val >= 0.025 and margin < 0.05:
            out = ("desteklenmiyor", skor, f"Kayitta aktif ses/muzik enerjisi var ({skor:.2f}, fark {margin:+.2f}).")
        elif best_pos >= 0.28 and margin >= 0.05 and rms_val < 0.025:
            out = ("destekleniyor", skor, f"Sessizlik/dusuk enerji baskin ({skor:.2f}, fark {margin:+.2f}).")
        else:
            out = ("desteklenmiyor", skor, f"Sessiz/olaysiz iddiasi desteklenmiyor ({skor:.2f}, fark {margin:+.2f}).")
    elif is_non_music:
        if best_pos >= 0.30 and margin >= 0.04:
            out = ("destekleniyor", skor, f"Hedef ses baskin ({skor:.2f}, fark {margin:+.2f}).")
        else:
            out = ("desteklenmiyor", skor, f"Seste bu olay belirgin degil ({skor:.2f}, fark {margin:+.2f}).")
    else:
        if best_pos >= 0.18 and margin >= -0.02:
            out = ("destekleniyor", skor, f"CLAP benzerligi ({skor:.2f}, fark {margin:+.2f}) destekleyici.")
        elif best_pos <= 0.08 or margin <= -0.06:
            out = ("desteklenmiyor", skor, f"CLAP benzerligi ({skor:.2f}, fark {margin:+.2f}) dusuk.")
        else:
            out = ("belirsiz", skor, f"CLAP benzerligi ({skor:.2f}, fark {margin:+.2f}) belirsiz.")

    logger.info("Iddia degerlendirildi | dosya=%s | durum=%s | skor=%.3f | fark=%+.2f", os.path.basename(dosya_yolu), out[0], skor, margin)
    _SCORE_CACHE[cache_key] = out
    return out
