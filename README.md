# Music Genre Intelligence and Song Longevity Prediction in Spotify Indonesia Daily Chart 

## Latar Belakang Project
Spotify Indonesia Daily Chart pada website kworb.net merupakan salah satu indikator yang dapat digunakan untuk melihat pola konsumsi musik masyarakat Indonesia dari waktu ke waktu. Dalam beberapa tahun terakhir, lagu-lagu KPOP dan Indonesian Pop secara konsisten mendominasi chart harian Spotify Indonesia.

Meskipun demikian, popularitas lagu tidak selalu identik dengan total akumulasi stream, tetapi juga faktor ketahanan atau longevity sebuah lagu selama di chart juga merupakan faktor yang penting. Beberapa lagu mampu bertahan selama ratusan hari, sementara lagu lainnya mengalami penurunan performa dalam waktu yang relatif singkat.

Project ini dikembangkan untuk menganalisis hubungan antara label industri musik, genre musik, mood lagu, serta metrik performa chart terhadap ketahanan lagu (song longevity) pada Spotify Indonesia Daily Chart. Selain melakukan analisis data, project ini juga membangun model Machine Learning untuk memprediksi kategori longevity lagu berdasarkan karakteristik performanya.

## Tujuan Project
1. Menganalisis karakteristik lagu KPOP dan Indonesian Pop yang berhasil masuk Spotify Indonesia Daily Chart.
2. Mengidentifikasi genre musik yang memiliki ketahanan chart paling tinggi berdasarkan metrik Days.
3. Mengelompokkan lagu ke dalam kategori Jangka Pendek, Jangka Menengah, dan Jangka Panjang menggunakan pendekatan tertile.
4. Membangun model Machine Learning yang mampu memprediksi kategori longevity lagu berdasarkan karakteristik performanya.
5. Menyediakan dashboard interaktif untuk eksplorasi data dan simulasi prediksi menggunakan streamlit.
   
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
