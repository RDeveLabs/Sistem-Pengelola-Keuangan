# 💰 Keuangan Pribadi

Aplikasi pencatatan dan pengelolaan keuangan pribadi berbasis **Python** dan **Flet** dengan antarmuka modern, responsif (Desktop & Mobile/Web), penyimpanan lokal **SQLite**, visualisasi grafik interaktif, serta fitur ekspor laporan ke **Microsoft Excel (`.xlsx`)**.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flet](https://img.shields.io/badge/Flet-1.1.4%2B-02569B?style=flat-square&logo=flutter&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![OpenPyXL](https://img.shields.io/badge/Export-Excel%20(.xlsx)-217346?style=flat-square&logo=microsoft-excel&logoColor=white)

---

## 📋 Daftar Isi

- [Tentang Proyek](#-tentang-proyek)
- [Fitur Utama](#-fitur-utama)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Struktur Proyek](#-struktur-proyek)
- [Cara Instalasi](#-cara-instalasi)
- [Cara Pakai](#-cara-pakai)
- [Build Aplikasi](#-build-aplikasi)
- [Penyimpanan Data](#-penyimpanan-data)

---

## 📖 Tentang Proyek

**Keuangan Pribadi** adalah aplikasi manajemen keuangan personal yang dirancang untuk membantu pengguna mencatat arus kas harian (pemasukan dan pengeluaran), memantau kondisi keuangan secara *real-time*, menganalisis tren keuangan melalui grafik, serta mengontrol pengeluaran menggunakan batas anggaran (*budgeting*) bulanan per kategori.

Aplikasi ini dibangun menggunakan framework **Flet** sehingga dapat dijalankan secara lintas platform—baik sebagai aplikasi **Desktop** (Windows, macOS, Linux), **Web**, maupun **Mobile** (Android & iOS)—dengan satu basis kode Python. Seluruh data tersimpan secara lokal menggunakan **SQLite**, sehingga cepat, ringan, dan dapat digunakan secara *offline*.

---

## ✨ Fitur Utama

- **Ringkasan Keuangan *Real-Time***: Menampilkan total **Saldo**, **Pemasukan**, **Pengeluaran**, serta indikator status (**Surplus** atau **Defisit**) secara langsung di bagian atas aplikasi.
- **Pencatatan Transaksi Mudah**: Formulir input cepat untuk pemasukan dan pengeluaran lengkap dengan pemilih tanggal (*DatePicker*), kategori bawaan atau kustom, serta catatan opsional.
- **Manajemen & Pencarian Transaksi**:
  - Pencarian cepat berdasarkan kategori atau catatan.
  - Pemilihan baris transaksi untuk melakukan **Edit** maupun **Hapus** (mendukung hapus banyak transaksi sekaligus dengan dialog konfirmasi).
- **Analisis Visual & Grafik**:
  - Visualisasi perbandingan pemasukan dan pengeluaran dalam bentuk **Grafik Batang** dan **Grafik Garis**.
  - Filter periode fleksibel: **Harian**, **Bulanan**, **6 Bulanan**, dan **Tahunan**.
  - Ringkasan **4 kategori pengeluaran terbesar** lengkap dengan *progress bar*.
- **Anggaran Bulanan (*Budgeting*)**:
  - Atur batas pengeluaran per kategori untuk bulan tertentu (`YYYY-MM`).
  - Pantau pemakaian melalui *progress bar* otomatis (indikator berubah menjadi merah apabila pemakaian mencapai **≥ 80%** dari batas anggaran).
- **Ekspor Laporan Excel**: Unduh seluruh riwayat transaksi ke format `.xlsx` (`laporan_keuangan.xlsx`) dengan kolom yang sudah tertata rapi.
- **Desain Responsif**: Tata letak otomatis menyesuaikan ukuran layar desktop maupun layar ponsel.

---

## 🛠 Teknologi yang Digunakan

| Komponen | Teknologi | Keterangan |
| :--- | :--- | :--- |
| Bahasa Pemrograman | Python `>= 3.10` | Bahasa utama aplikasi |
| Framework UI | `flet >= 1.1.4` | Antarmuka lintas platform (Desktop, Web, Mobile) |
| Basis Data | `sqlite3` | Penyimpanan lokal ringan bawaan Python |
| Ekspor Laporan | `openpyxl` | Pembuatan file Excel `.xlsx` |
| Tipografi | Poppins (`Regular` & `Bold`) | Aset font bawaan aplikasi |
| Packaging (Opsional) | Flet CLI / PyInstaller | Kompilasi ke executable (`.exe`, `.apk`, dll.) |

---

## 📂 Struktur Proyek

```text
python.py-main/
├── assets/
│   ├── fonts/                  # Font Poppins Regular & Bold
│   └── img/logo.png            # Logo aplikasi
├── database/
│   └── database.py             # Utilitas/skema database awal
├── src/
│   ├── assets/                 # Aset aplikasi untuk runtime & build Flet
│   │   ├── fonts/
│   │   └── icon.svg
│   ├── layanan/
│   │   ├── database.py         # Operasi CRUD SQLite (transaksi & anggaran)
│   │   └── ekspor.py           # Logika ekspor data ke format Excel (.xlsx)
│   ├── ui/
│   │   ├── komponen.py         # Komponen UI reusable (tombol, input, dialog, tabel)
│   │   ├── form_transaksi.py   # Panel tambah & formulir edit transaksi
│   │   ├── halaman_transaksi.py# Halaman daftar, pencarian, edit, hapus, & ekspor
│   │   ├── halaman_analisis.py # Halaman grafik batang/garis & kategori terbesar
│   │   └── halaman_anggaran.py # Halaman pengaturan & monitoring anggaran bulanan
│   ├── config.py               # Palet warna, kategori default, & konfigurasi periode
│   ├── utils.py                # Validasi angka & pemformatan mata uang Rupiah
│   └── main.py                 # Titik masuk utama aplikasi (entry point)
├── tests/
│   └── test_main.py            # Pengujian aplikasi
├── Keuangan.spec               # Konfigurasi build PyInstaller (Windows)
├── pyproject.toml              # Konfigurasi proyek, dependensi, & metadata Flet
└── requirements.txt            # Daftar dependensi untuk instalasi via pip
```

---

## 🚀 Cara Instalasi

### Prasyarat
- **Python 3.10** atau versi lebih baru.
- **uv** (direkomendasikan) atau **pip**.

### Opsi 1: Menggunakan `uv` (Direkomendasikan)

1. **Ekstrak atau clone repositori proyek**, lalu masuk ke direktori proyek:
   ```bash
   cd python.py-main
   ```

2. **Sinkronkan dependensi proyek**:
   ```bash
   uv sync
   ```

3. **Jalankan aplikasi**:
   - Mode **Desktop**:
     ```bash
     uv run flet run
     ```
   - Mode **Web**:
     ```bash
     uv run flet run --web
     ```

### Opsi 2: Menggunakan `pip` dan Virtual Environment

1. **Masuk ke direktori proyek**:
   ```bash
   cd python.py-main
   ```

2. **Buat dan aktifkan virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instal dependensi**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan aplikasi**:
   ```bash
   flet run src/main.py
   ```
   *(Atau `flet run --web src/main.py` untuk menjalankan di browser).*

---

## 📘 Cara Pakai

### 1. Mencatat Transaksi Baru
1. Pada panel **Transaksi baru** (di sisi kiri pada layar desktop atau bagian atas pada layar kecil), pilih jenis transaksi: **Pengeluaran** atau **Pemasukan**.
2. Masukkan nominal pada kolom **Jumlah (Rp)** (harus berupa angka lebih dari `0`).
3. Pilih **Kategori** dari daftar yang tersedia (*Gajian, Bonus, Freelance, Kebutuhan Pokok, Transportasi, Tagihan, Kesehatan, Hiburan, Lainnya*) atau ketik kategori baru.
4. *(Opsional)* Tambahkan keterangan pada kolom **Catatan**.
5. Klik tombol tanggal untuk memilih tanggal transaksi melalui kalender (bawaan otomatis tanggal hari ini).
6. Klik **Simpan** untuk menyimpan transaksi. Saldo dan ringkasan di bagian atas akan langsung diperbarui.

### 2. Mengelola & Mengekspor Transaksi (Tab `Transaksi`)
- **Mencari Transaksi**: Ketik kata kunci kategori atau catatan pada kolom pencarian di bagian atas daftar.
- **Mengedit Transaksi**: Klik **satu** baris transaksi hingga tersorot biru, lalu klik tombol **Edit**, ubah data pada dialog yang muncul, dan klik **Simpan**.
- **Menghapus Transaksi**: Klik satu atau beberapa baris transaksi yang ingin dihapus, lalu klik tombol **Hapus** dan konfirmasi penghapusan.
- **Ekspor ke Excel**: Klik tombol **Ekspor Excel** untuk menyimpan seluruh data transaksi ke file `laporan_keuangan.xlsx`.

### 3. Melihat Analisis Keuangan (Tab `Analisis`)
1. Buka tab **Analisis**.
2. Pilih rentang waktu yang diinginkan: **Harian**, **Bulanan**, **6 Bulanan**, atau **Tahunan**.
3. Pilih jenis visualisasi grafik: **Batang** atau **Garis**.
4. Di bawah grafik, lihat daftar **4 kategori pengeluaran terbesar** beserta *progress bar* proporsinya.

### 4. Mengatur Anggaran Bulanan (Tab `Anggaran`)
1. Buka tab **Anggaran**.
2. Masukkan bulan target dengan format `YYYY-MM` (contoh: `2026-12`).
3. Pilih **Kategori** dan isi **Batas (Rp)** yang diinginkan, lalu klik **Simpan anggaran**.
4. Pantau pemakaian anggaran secara otomatis. *Progress bar* akan berwarna **hijau** saat masih aman dan berubah menjadi **merah** jika pengeluaran kategori tersebut sudah mencapai **≥ 80%** dari batas anggaran.
5. Klik ikon tempat sampah pada baris anggaran jika ingin menghapusnya.

---

## 📦 Build Aplikasi

Anda dapat mengemas aplikasi ini menjadi aplikasi mandiri (*standalone*) menggunakan **Flet CLI**:

```bash
# Windows
flet build windows -v

# macOS
flet build macos -v

# Linux
flet build linux -v

# Android (.apk)
flet build apk -v

# iOS (.ipa)
flet build ipa -v

# Web
flet build web -v
```

> [!NOTE]
> Proyek ini juga menyertakan berkas [`Keuangan.spec`](Keuangan.spec) untuk *packaging* menggunakan **PyInstaller** di Windows. Jika menggunakan `Keuangan.spec`, pastikan path `version` di dalam berkas tersebut disesuaikan atau dihapus apabila tidak menggunakan file informasi versi lokal.

---

## 💾 Penyimpanan Data

Aplikasi menyimpan data transaksi dan anggaran ke dalam basis data SQLite bernama `keuangan.db`:
- **Saat dijalankan dari kode sumber**: Tersimpan di folder `database/keuangan.db` (atau sesuai variabel lingkungan `FLET_APP_STORAGE_DATA` jika diatur).
- **Saat dijalankan sebagai aplikasi hasil build (`.exe`)**: Tersimpan di direktori yang sama dengan file executable.
