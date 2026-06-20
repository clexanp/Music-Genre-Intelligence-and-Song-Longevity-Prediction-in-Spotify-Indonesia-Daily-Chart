## Music Genre Intelligence and Song Longevity Prediction in Spotify Indonesia Daily Chart 

Project ini merupakan aplikasi analisis dan prediksi ketahanan lagu pada Spotify Indonesia Daily Chart. Aplikasi dibuat menggunakan Python, Streamlit, dan model Machine Learning untuk menganalisis lagu berdasarkan label industri, genre musik, mood lagu, serta metrik performa chart.

## Cara Menjalankan Project

1. Membuat Environment Python

Buka Anaconda Prompt, lalu buat environment baru dengan Python 3.10 agar library yang digunakan lebih stabil.

```bash
conda create -n kworb_spotify python=3.10 -y
```

2. Mengaktifkan Environment

Setelah environment berhasil dibuat, aktifkan environment tersebut dengan perintah berikut:

```bash
conda activate kworb_spotify
```

3. Masuk ke Folder Project

Arahkan terminal ke folder tempat final project disimpan.

```bash
cd /d D:\Dokumen Bootcamp Dibimbing 2025\[WAJIB] Final Project
```

Jika folder project berada di lokasi lain, sesuaikan path folder sesuai lokasi penyimpanan di laptop masing-masing.

4. Membuka Project di Visual Studio Code

Setelah berada di folder project, buka Visual Studio Code dengan perintah:

```bash
code .
```

5. Memastikan Environment Aktif di VS Code

Di Visual Studio Code, buka terminal baru melalui menu:

Terminal > New Terminal

Pastikan terminal masih menggunakan environment:

```bash
(kworb_spotify)
```

Jika belum aktif, jalankan kembali:

```bash
conda activate kworb_spotify
```

6. Install Library yang Dibutuhkan

Install seluruh dependency project menggunakan file requirements.txt.

```bash
pip install -r requirements.txt
```

Tunggu sampai seluruh proses instalasi selesai.

7. Menjalankan Aplikasi Streamlit

Setelah semua library terinstall, jalankan aplikasi dengan perintah:

```bash
streamlit run app.py
```

Setelah perintah dijalankan, aplikasi akan terbuka otomatis di browser. Jika tidak terbuka otomatis, salin link lokal yang muncul di terminal, biasanya seperti:

```text
http://localhost:8501
```

## Update Notebook EDA

Notebook `notebooks/02_eda.ipynb` sudah dilengkapi dengan proses Exploratory Data Analysis yang lebih detail, meliputi:

- Validasi kualitas data, missing value, dan duplikasi.
- Statistik deskriptif metrik chart seperti Days, T10, Peak Rank, Peak Streams, dan Total Streams.
- Distribusi label industri, genre musik, dan mood lagu.
- Analisis longevity berdasarkan genre musik dan mood.
- Analisis hubungan Peak Streams dan Days.
- Matriks korelasi antar metrik chart.
- Deteksi outlier sederhana menggunakan metode IQR.
- Pembentukan target longevity menggunakan metode tertile.
- Ringkasan insight EDA untuk kebutuhan presentasi portfolio.

Catatan presentasi EDA juga tersedia pada file `reports/EDA_PRESENTATION_NOTES.md`.


## Struktur Notebook Analisis

Project ini dilengkapi beberapa notebook utama:

1. `01_data_preprocessing.ipynb` — proses persiapan data, pembersihan data, dan pembentukan dataset final.
2. `02_eda.ipynb` — proses Exploratory Data Analysis lengkap, termasuk distribusi data, korelasi, outlier, analisis genre, mood, dan longevity.
3. `03_modeling.ipynb` — proses modeling Random Forest, hyperparameter tuning, dan evaluasi model.
4. `04_model_interpretation.ipynb` — interpretasi model, feature importance, dan pembahasan faktor yang paling berkontribusi terhadap prediksi ketahanan lagu.

## File Pendukung Portfolio

Folder `reports/` berisi file tambahan untuk membantu presentasi portfolio:

- `correlation_matrix_numeric.csv`
- `outlier_summary_iqr.csv`
- `feature_importance_encoded.csv`
- `feature_importance_aggregated.csv`
- `genre_performance_summary.csv`
- `industry_label_summary.csv`
- `EDA_PRESENTATION_NOTES.md`
- `PORTFOLIO_PRESENTATION_ADDENDUM.md`

File-file tersebut dibuat agar proses analisis lebih mudah diaudit dan dijelaskan saat portfolio presentation.
