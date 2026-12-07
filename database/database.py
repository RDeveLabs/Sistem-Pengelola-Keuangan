"""
Modul Database - Dikerjakan oleh Anggota 1
Tugas: koneksi SQLite dan pembuatan tabel transaksi.
"""
from pathlib import Path
import sqlite3
import sys

# Saat jadi .exe, simpan database di samping .exe agar data tidak hilang
FOLDER = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
NAMA_DB = FOLDER / "keuangan.db"


def koneksi():
    """Membuka koneksi database dan membuat tabel bila belum ada."""
    conn = sqlite3.connect(NAMA_DB)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            jenis TEXT NOT NULL CHECK (jenis IN ('pemasukan','pengeluaran')),
            kategori TEXT NOT NULL,
            jumlah INTEGER NOT NULL CHECK (jumlah > 0),
            catatan TEXT
        )"""
    )
    return conn


if __name__ == "__main__":
    # Pengujian modul: jalankan dengan  python database.py
    conn = koneksi()
    print("Koneksi ke database berhasil.")
    print("Tabel 'transaksi' siap digunakan.")
    print("\nStruktur tabel transaksi:")
    print(f"{'No':<4}{'Kolom':<10}{'Tipe':<10}")
    for kolom in conn.execute("PRAGMA table_info(transaksi)"):
        print(f"{kolom[0]:<4}{kolom[1]:<10}{kolom[2]:<10}")
    conn.close()