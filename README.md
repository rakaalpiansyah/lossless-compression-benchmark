# Studi Komparasi Algoritma Kompresi Lossless pada Citra Digital

Aplikasi Web interaktif berbasis Python (menggunakan **Streamlit**) yang dirancang untuk melakukan studi analitik komparasi terhadap 3 algoritma kompresi data (*Lossless Compression*) pada sekumpulan gambar TIFF (.tiff / .tif) *uncompressed*.

Aplikasi ini ideal digunakan untuk keperluan penelitian, tugas kuliah (Sistem Multimedia, Pengolahan Citra Digital, dsb), maupun demonstrasi akademis yang membutuhkan antarmuka visual yang modern, interaktif, dan mudah dimengerti.

## Algoritma yang Dibandingkan

Ketiga algoritma ini bersifat **Lossless**, artinya tidak ada satupun piksel informasi visual yang dibuang untuk mengecilkan ukuran file.

1. **DEFLATE (zlib)**: Menggabungkan algoritma *LZ77* (mencari pola string berulang) dan *Huffman Coding* (memberikan kode bit lebih pendek untuk karakter yang sering muncul). Diciptakan tahun 1993, ini adalah metode kompresi paling umum dan cepat yang digunakan luas di internet (ZIP, PNG).
2. **BZip2**: Menggunakan *Burrows-Wheeler Transform (BWT)* untuk mengurutkan karakter serupa agar berdekatan, lalu diproses dengan *Move-to-Front (MTF)* transform dan diakhiri dengan *Huffman Coding*. Biasanya menghasilkan kompresi lebih baik dari DEFLATE namun berjalan jauh lebih lambat.
3. **LZMA (xz)**: Menggunakan variasi algoritma *Lempel-Ziv* dengan model probabilitas *Markov chain* berukuran besar. Sangat terkenal dengan rasio kompresinya yang luar biasa tinggi, namun membutuhkan sumber daya komputasi dan waktu paling banyak.

## Fitur Unggulan Web App

- **Tampilan Web Profesional**: Antarmuka modern yang dibangun di atas *Streamlit*, membuang kesan kaku program terminal/desktop.
- **Grafik Analisis Trade-Off**: Dilengkapi dengan bagan *Scatter Plot* interaktif untuk menganalisis keseimbangan (*trade-off*) antara waktu komputasi vs besaran reduksi yang dihasilkan setiap algoritma.
- **Tabel Data Komprehensif**: Menyajikan tabel pengurutan (*sortable*) seluruh metrik pengujian: *Ukuran Asli, Ukuran Hasil, Rasio Kompresi, Reduksi (%),* dan *Waktu Eksekusi (ms)*.
- **Galeri Perbandingan Visual (4 Kolom)**: Menjejerkan gambar Original berdampingan persis dengan hasil kompresi (DEFLATE, BZip2, LZMA) untuk membuktikan secara kasat mata bahwa kompresi bersifat *Lossless*.
- **Bulk Download (.zip)**: Memungkinkan pengguna mengunduh seluruh file hasil kompresi dalam satu klik (format `.zip`) untuk keperluan lampiran laporan atau inspeksi lokal.
- **Input Folder Lokal**: Mendukung pembacaan gambar secara *bulk* menggunakan alamat Path folder lokal tanpa perlu mengunggah satu per satu. (Syarat tugas: *minimal 10 gambar*).

## Cara Instalasi dan Menjalankan Program

Pastikan Anda memiliki Python versi 3.9 ke atas yang telah terpasang di komputer Anda.

1. **Buka Terminal / PowerShell / Command Prompt**.
2. Masuk ke direktori proyek ini:
   ```bash
   cd D:\semester6\SISMUL\3method
   ```
3. Install seluruh pustaka (*dependencies*) yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan aplikasi web menggunakan modul Streamlit:
   ```bash
   python -m streamlit run src/compression_study/web.py
   ```
5. Browser Anda akan secara otomatis membuka tab baru dengan alamat `http://localhost:8501`. Jika tidak, silakan buka link tersebut secara manual.

## Struktur Direktori Utama

```text
3method/
|-- outputs/                     # Direktori penampung hasil dekompresi/kompresi sementara
|   |-- compressed/              # Folder per percobaan berisi file biner dan report.json
|   |-- previews/                # File jpg hasil pemulihan dari file binary (Lossless preview)
|   `-- uploads/                 # File cache untuk upload gambar
|-- src/
|   `-- compression_study/
|       |-- algorithms.py        # Kumpulan fungsi logika algoritma kompresi 
|       |-- web.py               # (MAIN) Aplikasi Web Frontend Streamlit
|       |-- app.py               # Aplikasi Desktop (Tkinter/Legacy GUI)
|       |-- models.py            # Definisi struktur data (Dataclass)
|       |-- service.py           # Backend engine / Service kompresi massal
|       `-- utils.py             # Fungsi utilitas format byte & persentase
|-- tests/
|   `-- test_compression_service.py # Unit tests
|-- requirements.txt             # Dependensi Python (Streamlit, Pandas, Pillow)
`-- README.md                    # File dokumentasi ini
```

## Menjalankan Unit Tests (Opsional)
Jika Anda ingin memverifikasi keabsahan logika modul, Anda bisa menjalankan test bawaan:
```bash
python -m unittest discover -s tests
```
