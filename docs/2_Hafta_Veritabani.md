### 1. Veritabanı ER (Varlık-İlişki) Diyagramı

```mermaid
erDiagram
    KULLANICI ||--o{ SES_KAYDI : "yukler"
    KULLANICI ||--o{ RAPOR_GECMISI : "olusturur"
    SES_KAYDI ||--o{ ANALIZ_SONUCU : "analiz_edilir"
    MODEL ||--o{ ANALIZ_SONUCU : "kullanilir"
    ANALIZ_SONUCU ||--o{ OLAY_ZAMAN_DAMGASI : "saptar"
    ANALIZ_SONUCU ||--o{ AI_IDDIASI : "uretir"
    ANALIZ_SONUCU ||--o{ RAPOR_GECMISI : "disa_aktarilir"
    AI_IDDIASI ||--|| KANIT_DEGERLENDIRMESI : "degerlendirilir"

    KULLANICI {
        int id PK
        string ad_soyad
        string eposta UK
        string sifre_hash
        string rol
        datetime kayit_tarihi
    }
    SES_KAYDI {
        int id PK
        int kullanici_id FK
        string dosya_adi
        string dosya_yolu
        string format
        float sure_sn
        int ornekleme_hizi
        datetime yukleme_tarihi
    }
    MODEL {
        int id PK
        string model_adi
        string versiyon
        string model_tipi
    }
    ANALIZ_SONUCU {
        int id PK
        int ses_kaydi_id FK
        int model_id FK
        string durum
        int islem_suresi_ms
        float genel_guven_skoru
        datetime islem_tarihi
    }
    OLAY_ZAMAN_DAMGASI {
        int id PK
        int analiz_id FK
        string olay_adi
        float baslangic_sn
        float bitis_sn
        float guven_skoru
    }
    AI_IDDIASI {
        int id PK
        int analiz_id FK
        string metin
    }
    KANIT_DEGERLENDIRMESI {
        int id PK
        int iddia_id FK
        string durum
        float belirsizlik_puani
        string kanit_ozeti
    }
    RAPOR_GECMISI {
        int id PK
        int analiz_id FK
        int kullanici_id FK
        string format
        datetime olusturma_tarihi
    }
```

### 2. Veritabanı Şeması ve Veri Sözlüğü

| Tablo Adı | Sütun Adı | Veri Tipi (MSSQL) | Kısıtlama | Açıklama |
| :--- | :--- | :--- | :--- | :--- |
| **KULLANICI** | `id` | INT | PK, IDENTITY | Kullanıcı benzersiz kimliği |
| | `ad_soyad` | NVARCHAR(100) | NOT NULL | Kullanıcının tam adı |
| | `eposta` | NVARCHAR(150) | NOT NULL, UNIQUE | Giriş için e-posta adresi |
| | `sifre_hash` | NVARCHAR(255) | NOT NULL | Şifrelenmiş (hash) parola |
| | `rol` | NVARCHAR(20) | NOT NULL | `Admin` veya `Standart` |
| | `kayit_tarihi` | DATETIME | DEFAULT GETDATE() | Hesap oluşturma zamanı |
| **SES_KAYDI** | `id` | INT | PK, IDENTITY | Yüklenen sesin benzersiz kimliği |
| | `kullanici_id` | INT | FK (`KULLANICI.id`), NOT NULL | Sesi yükleyen kullanıcı ID'si |
| | `dosya_adi` | NVARCHAR(255) | NOT NULL | Orijinal dosya adı (ör. `sokak_kaydi.wav`) |
| | `dosya_yolu` | NVARCHAR(500) | NOT NULL | Sunucudaki dosya saklama yolu |
| | `format` | NVARCHAR(10) | NOT NULL | Dosya uzantısı (`WAV`, `MP3`, `FLAC`) |
| | `sure_sn` | FLOAT | NOT NULL | Saniye cinsinden ses uzunluğu |
| | `ornekleme_hizi` | INT | NOT NULL | Hz cinsinden örnekleme hızı (ör. `44100`) |
| | `yukleme_tarihi` | DATETIME | DEFAULT GETDATE() | Dosyanın yüklendiği tarih ve saat |
| **MODEL** | `id` | INT | PK, IDENTITY | Yapay zeka modeli kimliği |
| | `model_adi` | NVARCHAR(100) | NOT NULL | Model adı (ör. `Qwen-Audio`, `YAMNet`) |
| | `versiyon` | NVARCHAR(20) | NOT NULL | Model sürüm bilgisi |
| | `model_tipi` | NVARCHAR(20) | NOT NULL | `Temel` veya `Önerilen` |
| **ANALIZ_SONUCU** | `id` | INT | PK, IDENTITY | Analiz oturumu benzersiz kimliği |
| | `ses_kaydi_id` | INT | FK (`SES_KAYDI.id`), NOT NULL | Analiz edilen ses kaydı |
| | `model_id` | INT | FK (`MODEL.id`), NOT NULL | Analizde kullanılan model |
| | `durum` | NVARCHAR(20) | NOT NULL | `Tamamlandı` veya `Hata` |
| | `islem_suresi_ms` | INT | NOT NULL | Analizin milisaniye cinsinden süresi |
| | `genel_guven_skoru` | FLOAT | CHECK (0-1 arası) | Analizin ortalama güven puanı |
| | `islem_tarihi` | DATETIME | DEFAULT GETDATE() | Analizin gerçekleştiği tarih ve saat |
| **OLAY_ZAMAN_DAMGASI** | `id` | INT | PK, IDENTITY | Saptanan olay kimliği |
| | `analiz_id` | INT | FK (`ANALIZ_SONUCU.id`), NOT NULL | Olayın ait olduğu analiz |
| | `olay_adi` | NVARCHAR(100) | NOT NULL | Saptanan ses olayı (ör. `Köpek Havlaması`) |
| | `baslangic_sn` | FLOAT | NOT NULL | Olayın başladığı saniye |
| | `bitis_sn` | FLOAT | NOT NULL | Olayın bittiği saniye |
| | `guven_skoru` | FLOAT | NOT NULL, CHECK (0-1 arası) | Olayın tespit edilme güven skoru |
| **AI_IDDIASI** | `id` | INT | PK, IDENTITY | Modelin ürettiği iddianın kimliği |
| | `analiz_id` | INT | FK (`ANALIZ_SONUCU.id`), NOT NULL | İddianın ait olduğu analiz |
| | `metin` | NVARCHAR(MAX) | NOT NULL | Üretilen açıklama cümlesi |
| **KANIT_DEGERLENDIRMESI** | `id` | INT | PK, IDENTITY | Değerlendirme kaydı kimliği |
| | `iddia_id` | INT | FK (`AI_IDDIASI.id`), UNIQUE | Değerlendirilen iddia (1-1 ilişki) |
| | `durum` | NVARCHAR(50) | NOT NULL | `Destekleniyor`, `Çelişiyor`, `Doğrulanamıyor` |
| | `belirsizlik_puani` | FLOAT | NOT NULL, CHECK (0-1 arası) | 0 ile 1 arası model kararsızlık skoru |
| | `kanit_ozeti` | NVARCHAR(MAX) | NULL | Kararın dayandığı zaman/olay gerekçesi |
| **RAPOR_GECMISI** | `id` | INT | PK, IDENTITY | Dışa aktarılan rapor kimliği |
| | `analiz_id` | INT | FK (`ANALIZ_SONUCU.id`), NOT NULL | Raporlanan analiz |
| | `kullanici_id` | INT | FK (`KULLANICI.id`), NOT NULL | Raporu indiren kullanıcı |
| | `format` | NVARCHAR(10) | NOT NULL | `PDF`, `CSV` veya `JSON` |
| | `olusturma_tarihi` | DATETIME | DEFAULT GETDATE() | Raporun dışa aktarıldığı zaman |

### 3. Teknoloji Yığını Tablosu

| Katman | Seçilen Teknoloji | Kullanım Amacı |
| :--- | :--- | :--- |
| **İşletim Sistemi / İstemci** | Windows / Web Tarayıcı | Geliştirme ortamı ve son kullanıcı arayüzü erişimi |
| **Frontend (Arayüz)** | React.js | Dinamik ve kullanıcı dostu web arayüzünün oluşturulması |
| **Backend (Sunucu)** | FastAPI (Python) | Hızlı API uç noktalarının oluşturulması ve model yönetimi |
| **Veritabanı** | SQL Server (MSSQL) | Kullanıcı, ses ve analiz verilerinin güvenli, ilişkisel saklanması |
| **Yapay Zeka (Ses İşleme)** | librosa, PyTorch | Ses dalgalarının işlenmesi, spektrogram dönüşümleri |
| **Yapay Zeka (Modeller)** | Qwen-Audio / YAMNet (Quantize) | 4 GB VRAM kısıtına uygun ses-dil açıklaması ve zaman tespiti |
| **Prototip ve Tasarım** | Figma | Geliştirme öncesi birebir piksel mock-up ekran tasarımı |
| **Versiyon Kontrol** | Git & GitHub | Kaynak kod yönetimi ve proje dokümantasyonu |
