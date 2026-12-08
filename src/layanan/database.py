"""Semua perintah SQL ada di sini."""
import os
import shutil
import sqlite3
import sys
from pathlib import Path

LAMA = Path(__file__).resolve().parents[2] / "database" / "keuangan.db"
FOLDER = (Path(sys.executable).parent if getattr(sys, "frozen", False)  # exe hasil flet pack
          else Path(os.getenv("FLET_APP_STORAGE_DATA") or LAMA.parent))


def query(sql, nilai=()):
    FOLDER.mkdir(parents=True, exist_ok=True)
    db = FOLDER / "keuangan.db"
    if not db.exists() and LAMA.exists():
        shutil.copy(LAMA, db)  # bawa data lama sekali saja
    conn = sqlite3.connect(db)
    try:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS transaksi (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                         "tanggal TEXT NOT NULL, jenis TEXT NOT NULL, kategori TEXT NOT NULL, "
                         "jumlah INTEGER NOT NULL, catatan TEXT)")
            conn.execute("CREATE TABLE IF NOT EXISTS anggaran (bulan TEXT NOT NULL, kategori TEXT NOT NULL, "
                         "jumlah INTEGER NOT NULL, PRIMARY KEY (bulan, kategori))")
            return conn.execute(sql, nilai).fetchall()
    finally:
        conn.close()

def semua_transaksi():
    return query("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC")


def ambil_transaksi(idt):
    return query("SELECT * FROM transaksi WHERE id=?", (idt,))[0]


def tambah_transaksi(v):
    query("INSERT INTO transaksi (tanggal,jenis,kategori,jumlah,catatan) VALUES (?,?,?,?,?)", v)


def ubah_transaksi(idt, v):
    query("UPDATE transaksi SET tanggal=?,jenis=?,kategori=?,jumlah=?,catatan=? WHERE id=?", (*v, idt))


def hapus_transaksi(idt):
    query("DELETE FROM transaksi WHERE id=?", (idt,))


def hapus_anggaran(bulan, kategori):
    query("DELETE FROM anggaran WHERE bulan=? AND LOWER(kategori)=LOWER(?)", (bulan, kategori))


def simpan_anggaran(bulan, kategori, jumlah):
    hapus_anggaran(bulan, kategori)
    query("INSERT INTO anggaran VALUES (?,?,?)", (bulan, kategori, jumlah))


def daftar_anggaran(bulan):
    return query(
        "SELECT a.kategori, a.jumlah, COALESCE(SUM(t.jumlah),0) FROM anggaran a LEFT JOIN transaksi t "
        "ON t.jenis='pengeluaran' AND LOWER(t.kategori)=LOWER(a.kategori) AND substr(t.tanggal,1,7)=a.bulan "
        "WHERE a.bulan=? GROUP BY a.kategori, a.jumlah", (bulan,))
