# Hafta 3: Veri Hazırlığı, EDA ve AI Baseline Raporu

## 1. Veri Seti ve Bölünme Özeti (Clotho-AQA)
- **Toplam Sağlam Ses Dosyası:** 1.991 (0 bozuk dosya, 0 eksik değer)
- **Ses Özellikleri:** 15–30 saniye aralığında (ortalama ~22.5 sn), 44.1 kHz
- **Veri Bölünmesi (`data/splits/`):**
  - **Train:** 21.114 satır (1.173 benzersiz ses) — %59,0
  - **Val:** 6.192 satır (344 benzersiz ses) — %17,3
  - **Test (Dokunulmamış):** 8.514 satır (473 benzersiz ses) — %23,8
- **Not:** Öneri formundaki "en az 500 ses kaydı" hedefi fazlasıyla karşılanmıştır.

## 2. İlk AI Prototipi (Baseline) Mimarisi
- **Görev:** İkili (`yes` / `no`) iddia doğrulama (Train: 14.076 satır, Test: 5.676 satır)
- **Öznitelikler:** Ses için 13 MFCC (ortalama + standart sapma), Zero-Crossing Rate, RMS Enerji, Spectral Centroid; metin için TF-IDF (1–2 gram, max 3000 öznitelik).
- **Model:** Dengeli sınıf ağırlıklı (`class_weight='balanced'`) Logistic Regression.

## 3. Baseline Sonuçları ve Öneri Formu Hedef Karşılaştırması

| Metrik | Baseline Sonucu | Öneri Formu Hedefi | Durum / Yorum |
| :--- | :---: | :---: | :--- |
| **Desteklenmeyen İddia F1 (`no`)** | **0.6002** | **≥ 0.8500** | -0.2498 (Önerilen yöntemle geliştirilecek) |
| **Macro F1 Skoru** | **0.6307** | **≥ 0.8500** | -0.2193 |
| **Precision (Desteklenmeyen)** | **0.5682** | Yüksek Kesinlik | Referans değer |
| **Recall (Desteklenmeyen)** | **0.6361** | Yüksek Duyarlılık | Referans değer |
| **Genel Doğruluk (Accuracy)** | **0.6332** | - | Referans değer |
| **Yanlış Kabul / Halüsinasyon Oranı** | **%15.75** (894/5676) | **≥ %30 Azaltma** | Hedef: ≤ %11.02 |

## 4. Sonraki Adım
Temel model, sesin yalnızca küresel (global) istatistiklerini kullandığı için zamansal olay sırasını ve kanıt eşleştirmesini yakalayamamaktadır. Bir sonraki aşamada zamansal olay tespiti (YAMNet / ses-dil modeli) ve karşı-olgusal testlerle bu fark kapatılacaktır.
