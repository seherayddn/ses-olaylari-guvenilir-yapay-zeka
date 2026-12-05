# Hafta 6 - Hata Analizi

## 1. Kapsam
Bu belge, 6. hafta (AI Entegrasyonu) kapsam?nda `backend/ai_service.py` kod incelemesi s?ras?nda kesin olarak tespit edilen durumlar? i?erir.

## 2. Tespit Edilen Durumlar

| No | Yer | Tespit Edilen Durum | Etki |
| :--- | :--- | :--- | :--- |
| 1 | `backend/ai_service.py` (`CLAIM_PROFILES`, `non_music_keys`, `silence_keys`) | Baz? T?rk?e anahtar kelimelerde karakterler `?` olarak yer al?yor (`konu?ma`, `m?zik`, `?ark?`, `k?pek`, `ya?mur`, `ku?`, `alk??`, `r?zgar`, `olay? yok`). | Normal T?rk?e yaz?lan anahtar kelimeler bu bozuk anahtarlarla birebir e?le?miyor. |
| 2 | `backend/ai_service.py` (`_build_prompts`) | `CLAIM_PROFILES` i?inde e?le?en anahtar bulunmad???nda `pos_list = [low]` atan?yor. | E?le?meyen ifadeler do?rudan modele (`low` de?eriyle) aktar?l?yor. |
