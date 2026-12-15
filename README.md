# Montra - Sistem Pengelola Keuangan

Aplikasi pencatatan dan pengelolaan keuangan pribadi berbasis **Python** dan **Flet** dengan antarmuka modern, responsif (Desktop & Mobile/Web), penyimpanan lokal **SQLite**, visualisasi grafik interaktif, serta fitur ekspor laporan ke **Microsoft Excel (`.xlsx`)**.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/montra-logo-dark.png">
  <img src="docs/brand/montra-logo-light.png" alt="MONTRA – Money Tracker" width="440">
</picture>

**Catat uang masuk dan keluar, pantau saldo, dan jaga anggaran bulanan. Semua tersimpan di perangkat Anda sendiri.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flet](https://img.shields.io/badge/Flet-1.1.4%2B-02569B?style=flat-square&logo=flutter&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Android%20%7C%20Windows%20%7C%20Linux-1B3B6F?style=flat-square)
![Offline](https://img.shields.io/badge/Mode-Offline-1C7293?style=flat-square)

</div>

---

## 📋 Daftar Isi

- [Tentang Proyek](#-tentang-proyek)
- [Fitur Utama](#-fitur-utama)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Cara Pakai](#-cara-pakai)

---

## 📖 Tentang Proyek

**Montra** adalah aplikasi pengelola keuangan pribadi yang dirancang untuk membantu pengguna mengatur dan memantau kondisi keuangan secara lebih mudah, praktis, dan terstruktur.

Dibangun menggunakan Python dengan framework Flet, **Montra** menyediakan berbagai fitur untuk mencatat pemasukan dan pengeluaran, memantau saldo secara real-time, mengelola anggaran bulanan, serta menganalisis pola keuangan melalui visualisasi grafik interaktif.

Aplikasi ini dibangun menggunakan framework **Flet** sehingga dapat dijalankan secara lintas platform—baik sebagai aplikasi **Desktop** (Windows, macOS, Linux), **Web**, maupun **Mobile** (Android & iOS)—dengan satu basis kode Python. Seluruh data tersimpan secara lokal menggunakan **SQLite**, sehingga cepat, ringan, dan dapat digunakan secara *offline*.

Dengan antarmuka yang responsif dan dukungan lintas platform, **Montra** menjadi solusi sederhana untuk membantu pengguna mengelola keuangan pribadi dengan lebih terorganisir.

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
