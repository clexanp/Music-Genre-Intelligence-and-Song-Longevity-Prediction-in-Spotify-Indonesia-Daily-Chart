# Music Genre Intelligence and Song Longevity Prediction in Spotify Indonesia Daily Chart 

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

File-file tersebut dibuat agar proses analisis lebih mudah diaudit dan dijelaskan saat portfolio presentation.
