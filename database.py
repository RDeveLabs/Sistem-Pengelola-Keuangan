"""
Modul Database - Dikerjakan oleh Anggota 1
Tugas: koneksi SQLite dan pembuatan tabel transaksi.
"""

import os
import sqlite3

NAMA_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keuangan.db")


def koneksi():
    """Membuka koneksi database dan membuat tabel bila belum ada."""
    conn = sqlite3.connect(NAMA_DB)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            jenis TEXT NOT NULL CHECK (jenis IN ('pemasukan', 'pengeluaran')),
            kategori TEXT NOT NULL,
            jumlah INTEGER NOT NULL CHECK (jumlah > 0),
            catatan TEXT
        )
        """
    )
    conn.commit()
    return conn


def main():
    """Pengujian modul: jalankan dengan `python database.py`."""
    conn = koneksi()

    print("Koneksi ke database berhasil.")
    print("Tabel 'transaksi' siap digunakan.")

    print("\nStruktur tabel transaksi:")
    print(f"{'No':<4}{'Kolom':<12}{'Tipe':<10}")
    print("-" * 26)
    for kolom in conn.execute("PRAGMA table_info(transaksi)"):
        print(f"{kolom[0]:<4}{kolom[1]:<12}{kolom[2]:<10}")

    conn.close()


if __name__ == "__main__":
    main()