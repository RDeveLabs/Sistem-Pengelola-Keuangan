"""
Modul Laporan - Dikerjakan oleh Anggota 3
Tugas: menampilkan riwayat dan ringkasan keuangan.
"""
from src.utils import rupiah


def riwayat(conn):
    print("\n--- Riwayat Transaksi ---")
    baris = conn.execute(
        "SELECT id, tanggal, jenis, kategori, jumlah, catatan "
        "FROM transaksi ORDER BY tanggal DESC, id DESC"
    ).fetchall()
    if not baris:
        print("Belum ada transaksi.")
        return
    print(f"{'ID':<4}{'Tanggal':<12}{'Jenis':<13}{'Kategori':<12}{'Jumlah':<16}Catatan")
    for r in baris:
        print(f"{r[0]:<4}{r[1]:<12}{r[2]:<13}{r[3]:<12}{rupiah(r[4]):<16}{r[5] or ''}")


def ringkasan(conn):
    print("\n--- Ringkasan Keuangan ---")
    masuk = conn.execute(
        "SELECT COALESCE(SUM(jumlah),0) FROM transaksi WHERE jenis='pemasukan'"
    ).fetchone()[0]
    keluar = conn.execute(
        "SELECT COALESCE(SUM(jumlah),0) FROM transaksi WHERE jenis='pengeluaran'"
    ).fetchone()[0]
    print(f"Total pemasukan  : {rupiah(masuk)}")
    print(f"Total pengeluaran: {rupiah(keluar)}")
    print(f"Saldo            : {rupiah(masuk - keluar)}")
    print("\nPengeluaran per kategori:")
    for kategori, total in conn.execute(
        "SELECT kategori, SUM(jumlah) FROM transaksi "
        "WHERE jenis='pengeluaran' GROUP BY kategori ORDER BY 2 DESC"
    ):
        print(f"  - {kategori}: {rupiah(total)}")