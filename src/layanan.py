"""Logika data tanpa GUI, bisa dipakai ulang untuk versi web/Android."""
from datetime import datetime

from database.database import koneksi


def buka():
    conn = koneksi()
    conn.execute("CREATE TABLE IF NOT EXISTS anggaran (bulan TEXT NOT NULL, kategori TEXT NOT NULL, "
                 "jumlah INTEGER NOT NULL, PRIMARY KEY (bulan, kategori))")
    return conn


def angka(teks):
    n = int(teks.strip().replace("Rp", "").replace(".", "").replace(",", ""))
    if n <= 0:
        raise ValueError("Jumlah harus lebih dari 0")
    return n


def semua(conn):
    return conn.execute("SELECT id,tanggal,jenis,kategori,jumlah,catatan FROM transaksi "
                        "ORDER BY tanggal DESC, id DESC").fetchall()


def tambah(conn, tanggal, jenis, kategori, jumlah, catatan):
    datetime.strptime(tanggal, "%Y-%m-%d")
    with conn:
        conn.execute("INSERT INTO transaksi (tanggal,jenis,kategori,jumlah,catatan) VALUES (?,?,?,?,?)",
                     (tanggal, jenis, kategori.strip() or "lainnya", angka(jumlah), catatan.strip()))


def hapus(conn, daftar_id):
    with conn:
        conn.executemany("DELETE FROM transaksi WHERE id=?", [(i,) for i in daftar_id])


def simpan_anggaran(conn, bulan, kategori, jumlah):
    datetime.strptime(bulan, "%Y-%m")
    kategori, n = kategori.strip(), angka(jumlah)
    if not kategori:
        raise ValueError("Kategori wajib diisi")
    with conn:
        hapus_anggaran(conn, bulan, kategori)
        conn.execute("INSERT INTO anggaran VALUES (?,?,?)", (bulan, kategori, n))


def hapus_anggaran(conn, bulan, kategori):
    conn.execute("DELETE FROM anggaran WHERE bulan=? AND LOWER(kategori)=LOWER(?)", (bulan, kategori))


def anggaran(conn, bulan):
    return conn.execute(
        "SELECT a.kategori, a.jumlah, COALESCE(SUM(t.jumlah),0) FROM anggaran a LEFT JOIN transaksi t "
        "ON t.jenis='pengeluaran' AND LOWER(t.kategori)=LOWER(a.kategori) AND substr(t.tanggal,1,7)=a.bulan "
        "WHERE a.bulan=? GROUP BY a.kategori, a.jumlah", (bulan,)).fetchall()
