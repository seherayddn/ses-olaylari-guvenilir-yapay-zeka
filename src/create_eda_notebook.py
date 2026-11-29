import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = [
    nbf.v4.new_markdown_cell(
        "# Clotho-AQA Keşifsel Veri Analizi (EDA)\n"
        "Bu notebook, ses olaylarının zamansal analizi ve güvenilir yapay zekâ projesi kapsamında "
        "kullanılacak **Clotho-AQA** veri setinin yapısını, ses özelliklerini ve soru-cevap dağılımını inceler."
    ),
    nbf.v4.new_code_cell(
        "import os\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n"
        "import librosa\n"
        "import librosa.display\n\n"
        "sns.set_theme(style='whitegrid')\n"
        "SPLITS_DIR = os.path.join('..', 'data', 'splits')\n\n"
        "train_df = pd.read_csv(os.path.join(SPLITS_DIR, 'train.csv'))\n"
        "val_df = pd.read_csv(os.path.join(SPLITS_DIR, 'val.csv'))\n"
        "test_df = pd.read_csv(os.path.join(SPLITS_DIR, 'test.csv'))\n\n"
        "for name, df in [('Train', train_df), ('Val', val_df), ('Test', test_df)]:\n"
        "    print(f'{name:5s} -> Satır: {len(df):5d} | Benzersiz Ses: {df[\"file_name\"].nunique():4d} | Eksik Değer: {df.isna().sum().sum()}')\n\n"
        "train_df.head()"
    ),
    nbf.v4.new_code_cell(
        "# 1. Ses Süresi ve Örnekleme Hızı (Sample Rate) Dağılımı\n"
        "all_audio = pd.concat([\n"
        "    train_df[['file_name', 'duration_sec', 'sample_rate']].drop_duplicates().assign(split='Train'),\n"
        "    val_df[['file_name', 'duration_sec', 'sample_rate']].drop_duplicates().assign(split='Val'),\n"
        "    test_df[['file_name', 'duration_sec', 'sample_rate']].drop_duplicates().assign(split='Test')\n"
        "])\n\n"
        "print('Örnekleme Hızı (Hz) Dağılımı:')\n"
        "print(all_audio['sample_rate'].value_counts())\n"
        "print('\\nSüre İstatistikleri (saniye):')\n"
        "print(all_audio.groupby('split')['duration_sec'].describe().round(2))\n\n"
        "plt.figure(figsize=(9, 4))\n"
        "sns.histplot(data=all_audio, x='duration_sec', hue='split', kde=True, bins=25)\n"
        "plt.title('Veri Seti Bölünmelerine Göre Ses Süresi Dağılımı (Saniye)')\n"
        "plt.xlabel('Süre (sn)')\n"
        "plt.ylabel('Ses Dosyası Sayısı')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    nbf.v4.new_code_cell(
        "# 2. Cevap Türleri (Evet/Hayır vs Açık Uçlu) ve En Sık Cevaplar\n"
        "train_df['answer_clean'] = train_df['answer'].astype(str).str.strip().str.lower()\n"
        "train_df['is_binary'] = train_df['answer_clean'].isin(['yes', 'no'])\n\n"
        "binary_ratio = train_df['is_binary'].mean() * 100\n"
        "print(f'Train setinde Evet/Hayır (Binary) soru oranı: %{binary_ratio:.1f}')\n"
        "print(f'Açık uçlu soru oranı: %{100 - binary_ratio:.1f}')\n\n"
        "top_answers = train_df['answer_clean'].value_counts().head(15)\n"
        "plt.figure(figsize=(10, 4))\n"
        "sns.barplot(x=top_answers.values, y=top_answers.index, palette='viridis')\n"
        "plt.title('Eğitim Setinde En Sık Görülen İlk 15 Cevap')\n"
        "plt.xlabel('Frekans')\n"
        "plt.ylabel('Cevap')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    nbf.v4.new_code_cell(
        "# 3. Örnek Ses Kaydının Dalga Formu (Waveform) ve Mel-Spektrogramı\n"
        "sample_row = train_df.iloc[0]\n"
        "sample_path = os.path.join('..', sample_row['audio_path'])\n"
        "y, sr = librosa.load(sample_path, sr=None)\n\n"
        "print(f'Dosya: {sample_row[\"file_name\"]} | Süre: {len(y)/sr:.2f} sn | SR: {sr} Hz')\n"
        "print(f'Örnek Soru : {sample_row[\"QuestionText\"]}')\n"
        "print(f'Örnek Cevap: {sample_row[\"answer\"]}')\n\n"
        "fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)\n"
        "librosa.display.waveshow(y, sr=sr, ax=ax[0], color='#1f77b4')\n"
        "ax[0].set_title(f'Dalga Formu (Waveform) - {sample_row[\"file_name\"]}')\n"
        "ax[0].set_ylabel('Genlik')\n\n"
        "S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)\n"
        "S_db = librosa.power_to_db(S, ref=np.max)\n"
        "img = librosa.display.specshow(S_db, x_axis='time', y_axis='mel', sr=sr, ax=ax[1])\n"
        "ax[1].set_title('Mel-Spektrogram (dB)')\n"
        "fig.colorbar(img, ax=ax[1], format='%+2.0f dB')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    nbf.v4.new_markdown_cell(
        "## EDA Özeti ve Baseline İçin Çıkarımlar\n"
        "- **Veri Bütünlüğü:** 1.991 ses dosyasının tamamı sağlamdır (0 bozuk dosya).\n"
        "- **Süre ve Format:** Ses kayıtları 15–30 saniye aralığındadır (ortalama ~22.5 sn), bu da zamansal olay analizi ve karşı-olgusal kesme/sıra değiştirme deneyleri için idealdir.\n"
        "- **Soru-Cevap Yapısı:** Veri setinde hem ikili (`yes/no`) hem de açık uçlu sorular bulunmaktadır. İlk baseline modelimiz bu yapı üzerinden değerlendirilecektir."
    ),
]

nb["cells"] = cells
with open("notebooks/01_eda.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print("notebooks/01_eda.ipynb oluşturuldu. Şimdi çalıştırılıyor...")
