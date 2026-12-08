"""Database dan ekspor Excel. Berdiri sendiri di src/ agar ikut ter-build."""
import io
import os
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

LAMA = Path(__file__).resolve().parent.parent / "database" / "keuangan.db"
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


def angka(teks):
    n = int((teks or "").replace("Rp", "").replace(".", "").replace(",", "").strip())
    if n <= 0:
        raise ValueError
    return n


def rupiah(n):
    return ("-" if n < 0 else "") + f"Rp {abs(n):,}".replace(",", ".")


def excel(baris):
    wb = Workbook()
    wb.active.append(["ID", "Tanggal", "Jenis", "Kategori", "Jumlah (Rp)", "Catatan"])
    for r in baris:
        wb.active.append(list(r))
    for k, lebar in zip("ABCDEF", (6, 14, 14, 18, 16, 30)):
        wb.active.column_dimensions[k].width = lebar
    hasil = io.BytesIO()
    wb.save(hasil)
    return hasil.getvalue()
