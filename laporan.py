"""
Modul Laporan - Dikerjakan oleh Anggota 3
Tugas: menampilkan riwayat dan ringkasan keuangan.
"""

import os
import sqlite3
from datetime import date

TABEL = "transaksi"  # samakan dengan nama tabel di database.py
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keuangan.db")


def rupiah(angka):
    """Format angka menjadi Rp 1.500.000."""
    return "Rp " + f"{angka:,}".replace(",", ".")


def buat_tabel(conn):
    """Buat tabel jika belum ada."""
    conn.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {TABEL} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            jenis TEXT NOT NULL,
            kategori TEXT NOT NULL,
            jumlah INTEGER NOT NULL,
            catatan TEXT
        )
        """
    )
    conn.commit()


def isi_data_contoh(conn):
    """Tambah beberapa data contoh agar laporan ada isinya."""
    hari_ini = date.today().isoformat()
    data = [
        (hari_ini, "pemasukan", "gaji", 5000000, "Gaji bulanan"),
        (hari_ini, "pengeluaran", "makan", 350000, "Makan seminggu"),
        (hari_ini, "pengeluaran", "transport", 150000, "Bensin"),
        (hari_ini, "pengeluaran", "makan", 80000, "Kopi dan snack"),
        (hari_ini, "pemasukan", "bonus", 500000, ""),
    ]
    try:
        conn.executemany(
            f"""
            INSERT INTO {TABEL} (tanggal, jenis, kategori, jumlah, catatan)
            VALUES (?, ?, ?, ?, ?)
            """,
            data,
        )
        conn.commit()
        print("\nData contoh berhasil ditambahkan!")
    except sqlite3.Error as e:
        print("Gagal menambahkan data contoh:", e)


def riwayat(conn):
    print("\n--- Riwayat Transaksi ---")

    try:
        baris = conn.execute(
            f"SELECT id, tanggal, jenis, kategori, jumlah, catatan "
            f"FROM {TABEL} ORDER BY tanggal DESC, id DESC"
        ).fetchall()
    except sqlite3.Error as e:
        print("Gagal membaca riwayat:", e)
        return

    if not baris:
        print("Belum ada transaksi.")
        return

    print(f"{'ID':<4}{'Tanggal':<12}{'Jenis':<13}{'Kategori':<12}{'Jumlah':<16}Catatan")
    print("-" * 70)
    for r in baris:
        print(
            f"{r[0]:<4}{r[1]:<12}{r[2]:<13}{r[3]:<12}"
            f"{rupiah(r[4]):<16}{r[5] or '-'}"
        )


def ringkasan(conn):
    print("\n--- Ringkasan Keuangan ---")

    try:
        masuk = conn.execute(
            f"SELECT COALESCE(SUM(jumlah), 0) FROM {TABEL} WHERE jenis = 'pemasukan'"
        ).fetchone()[0]
        keluar = conn.execute(
            f"SELECT COALESCE(SUM(jumlah), 0) FROM {TABEL} WHERE jenis = 'pengeluaran'"
        ).fetchone()[0]

        print(f"Total pemasukan  : {rupiah(masuk)}")
        print(f"Total pengeluaran: {rupiah(keluar)}")
        print(f"Saldo            : {rupiah(masuk - keluar)}")

        print("\nPengeluaran per kategori:")
        hasil = conn.execute(
            f"SELECT kategori, SUM(jumlah) FROM {TABEL} "
            f"WHERE jenis = 'pengeluaran' GROUP BY kategori ORDER BY 2 DESC"
        ).fetchall()

        if not hasil:
            print("  (belum ada pengeluaran)")
        for kategori, total in hasil:
            print(f"  - {kategori}: {rupiah(total)}")
    except sqlite3.Error as e:
        print("Gagal membuat ringkasan:", e)


def main():
    conn = sqlite3.connect(DB_PATH)
    buat_tabel(conn)

    while True:
        print("\n===== MENU LAPORAN =====")
        print("1. Riwayat transaksi")
        print("2. Ringkasan keuangan")
        print("3. Isi data contoh")
        print("0. Keluar")

        menu = input("Pilih menu: ").strip()

        if menu == "1":
            riwayat(conn)
        elif menu == "2":
            ringkasan(conn)
        elif menu == "3":
            isi_data_contoh(conn)
        elif menu == "0":
            print("Terima kasih!")
            break
        else:
            print("Menu tidak valid.")

    conn.close()


if __name__ == "__main__":
    main()