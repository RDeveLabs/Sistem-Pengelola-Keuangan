"""
Modul Transaksi - Dikerjakan oleh Anggota 2
Tugas: menambah dan menghapus transaksi.
"""
from datetime import date

from src.utils import input_angka
from src.laporan import riwayat


def tambah(conn):
    print("\n--- Tambah Transaksi ---")
    pilihan = input("Jenis (1=Pemasukan, 2=Pengeluaran): ").strip()
    if pilihan not in ("1", "2"):
        print("Pilihan tidak valid.")
        return
    jenis = "pemasukan" if pilihan == "1" else "pengeluaran"
    kategori = input("Kategori (contoh: makan, gaji, transport): ").strip() or "lainnya"
    jumlah = input_angka("Jumlah (Rp): ")
    catatan = input("Catatan (opsional): ").strip()
    tanggal = input("Tanggal (YYYY-MM-DD, kosong = hari ini): ").strip() or str(date.today())
    conn.execute(
        "INSERT INTO transaksi (tanggal, jenis, kategori, jumlah, catatan) VALUES (?,?,?,?,?)",
        (tanggal, jenis, kategori, jumlah, catatan),
    )
    conn.commit()
    print("Transaksi tersimpan.")


def hapus(conn):
    riwayat(conn)
    try:
        id_transaksi = int(input("\nMasukkan ID yang akan dihapus: "))
    except ValueError:
        print("ID tidak valid.")
        return
    cur = conn.execute("DELETE FROM transaksi WHERE id=?", (id_transaksi,))
    conn.commit()
    print("Data dihapus." if cur.rowcount else "ID tidak ditemukan.")