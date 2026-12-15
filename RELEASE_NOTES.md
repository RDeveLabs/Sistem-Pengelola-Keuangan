# Catatan Rilis MONTRA v0.1.0

Teks di bawah siap ditempel ke halaman **Releases** (GitHub) atau halaman toko aplikasi.

---

## 1. Deskripsi rilis (GitHub Releases)

**Judul:** MONTRA v0.1.0, rilis perdana

**MONTRA (Money Tracker)** adalah aplikasi pencatat keuangan pribadi yang berjalan sepenuhnya offline. Catat pemasukan dan pengeluaran, lihat tren lewat grafik, dan jaga pengeluaran dengan anggaran bulanan.

### ✨ Yang ada di rilis ini
- Ringkasan saldo, pemasukan, pengeluaran, dan status surplus/defisit
- Catat transaksi dengan kategori siap pakai atau kategori sendiri
- Cari, **edit**, dan hapus transaksi
- Grafik **batang** dan **garis** per **hari, bulan, 6 bulan, atau tahun**
- Anggaran bulanan per kategori dengan peringatan warna saat pemakaian ≥ 80%
- Ekspor riwayat ke **Excel (.xlsx)**
- Tampilan menyesuaikan layar ponsel dan komputer
- Data tersimpan lokal di perangkat, tanpa akun dan tanpa internet

### 📥 Unduhan
| Platform | Berkas |
| :--- | :--- |
| Android (64-bit) | `MONTRA-v0.1.0.apk` |
| Windows | `MONTRA-v0.1.0-windows.exe` |

### ⚠️ Catatan pemasangan
- **Android:** izinkan instal dari sumber tidak dikenal saat memasang APK. HP Android 32-bit lama tidak didukung.
- **Windows:** jika muncul peringatan SmartScreen, pilih *More info → Run anyway*. Database tersimpan di folder yang sama dengan `.exe`, jadi simpan file ini di folder yang tidak dihapus.
- Ini rilis awal. Mohon laporkan masalah lewat *Issues*.

---

## 2. Deskripsi toko aplikasi

**Nama:** MONTRA - Money Tracker

**Deskripsi singkat (maks. 80 karakter):**
Catat keuangan pribadi, pantau saldo, dan atur anggaran. Offline.

**Deskripsi lengkap:**

MONTRA adalah pencatat keuangan pribadi yang simpel, cepat, dan bekerja tanpa internet.

Catat setiap pemasukan dan pengeluaran dalam beberapa ketukan. Saldo, total pemasukan, dan total pengeluaran selalu terlihat di bagian atas layar, lengkap dengan status surplus atau defisit.

FITUR
• Catat transaksi dengan kategori siap pakai (Gajian, Kebutuhan Pokok, Transportasi, Tagihan, dan lainnya) atau tulis kategori sendiri
• Salah memilih pemasukan atau pengeluaran? Edit transaksinya kapan saja
• Cari transaksi berdasarkan kategori atau catatan
• Grafik batang dan garis per hari, bulan, 6 bulan, atau tahun
• Lihat 4 kategori pengeluaran terbesar
• Anggaran bulanan per kategori, dengan penanda warna saat pemakaian mendekati batas
• Ekspor seluruh riwayat ke Excel (.xlsx)

PRIVASI
Data Anda tersimpan di perangkat. MONTRA tidak meminta akun dan tidak mengirim data ke server.

**Kata kunci:** pencatat keuangan, catatan keuangan, money tracker, anggaran bulanan, pengeluaran harian, budget

---

## 3. Daftar periksa sebelum rilis

- [ ] Jalankan `flet build apk`, pasang di HP asli, dan uji simpan, edit, hapus, kalender, dan **Ekspor Excel**
- [ ] Jalankan `flet pack` di Windows, lalu uji `.exe` di komputer lain
- [ ] Samakan nama aplikasi di dalam jendela (`page.title` di `src/main.py`) dengan **MONTRA**
- [ ] Beri nama berkas rilis sesuai versi, misalnya `MONTRA-v0.1.0.apk`
- [ ] Untuk Play Store: buat kunci penandatanganan sendiri dan simpan dengan aman, lalu gunakan `flet build aab`
