"""
Modul Transaksi - Dikerjakan oleh Anggota 2
Tugas: menambah dan menghapus transaksi.
"""

import os
import sqlite3
from datetime import date

TABEL = "transaksi"  # samakan dengan nama tabel di database.py
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keuangan.db")


def input_angka(pesan):
    """Minta input angka bulat positif sampai valid."""
    while True:
        teks = input(pesan).strip().replace(".", "")
        try:
            nilai = int(teks)
            if nilai <= 0:
                print("Angka harus lebih dari 0.")
                continue
            return nilai
        except ValueError:
            print("Masukkan angka yang valid.")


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


def lihat(conn):
    print("\n--- Daftar Transaksi ---")

    try:
        baris = conn.execute(
            f"""
            SELECT id, tanggal, jenis, kategori, jumlah, catatan
            FROM {TABEL}
            ORDER BY tanggal DESC, id DESC
            """
        ).fetchall()
    except sqlite3.Error as e:
        print("Gagal membaca transaksi:", e)
        return

    if not baris:
        print("Belum ada transaksi.")
        return

    print(f"{'ID':<4} {'Tanggal':<12} {'Jenis':<12} {'Kategori':<12} {'Jumlah':>12}  Catatan")
    print("-" * 70)

    total_masuk = 0
    total_keluar = 0

    for id_, tanggal, jenis, kategori, jumlah, catatan in baris:
        print(
            f"{id_:<4} {tanggal:<12} {jenis:<12} {kategori:<12} "
            f"{jumlah:>12,}  {catatan or '-'}"
        )
        if jenis == "pemasukan":
            total_masuk += jumlah
        else:
            total_keluar += jumlah

    print("-" * 70)
    print(f"Total pemasukan  : Rp {total_masuk:,}")
    print(f"Total pengeluaran: Rp {total_keluar:,}")
    print(f"Saldo            : Rp {total_masuk - total_keluar:,}")


def tambah(conn):
    print("\n--- Tambah Transaksi ---")

    pilihan = input("Jenis (1=Pemasukan, 2=Pengeluaran): ").strip()
    if pilihan not in ("1", "2"):
        print("Pilihan tidak valid.")
        return

    jenis = "pemasukan" if pilihan == "1" else "pengeluaran"

    kategori = input(
        "Kategori (contoh: makan, gaji, transport): "
    ).strip() or "lainnya"

    jumlah = input_angka("Jumlah (Rp): ")
    catatan = input("Catatan (opsional): ").strip()

    tanggal_input = input(
        "Tanggal (YYYY-MM-DD, kosong = hari ini): "
    ).strip()

    if tanggal_input == "":
        tanggal = date.today().isoformat()
    else:
        try:
            tanggal = date.fromisoformat(tanggal_input).isoformat()
        except ValueError:
            print("Format tanggal tidak valid!")
            return

    try:
        conn.execute(
            f"""
            INSERT INTO {TABEL}
            (tanggal, jenis, kategori, jumlah, catatan)
            VALUES (?, ?, ?, ?, ?)
            """,
            (tanggal, jenis, kategori, jumlah, catatan),
        )
        conn.commit()
        print("\nTransaksi berhasil ditambahkan!")
    except sqlite3.Error as e:
        print("Gagal menambahkan transaksi:", e)


def hapus(conn):
    print("\n--- Hapus Transaksi ---")

    id_hapus = input_angka("ID transaksi yang dihapus: ")

    try:
        data = conn.execute(
            f"SELECT * FROM {TABEL} WHERE id = ?", (id_hapus,)
        ).fetchone()

        if data is None:
            print("Transaksi dengan ID tersebut tidak ditemukan.")
            return

        konfirmasi = input(
            f"Yakin hapus transaksi ID {id_hapus}? (y/n): "
        ).strip().lower()

        if konfirmasi != "y":
            print("Penghapusan dibatalkan.")
            return

        conn.execute(f"DELETE FROM {TABEL} WHERE id = ?", (id_hapus,))
        conn.commit()
        print("\nTransaksi berhasil dihapus!")
    except sqlite3.Error as e:
        print("Gagal menghapus transaksi:", e)


def main():
    conn = sqlite3.connect(DB_PATH)
    buat_tabel(conn)

    while True:
        print("\n===== MENU TRANSAKSI =====")
        print("1. Lihat transaksi")
        print("2. Tambah transaksi")
        print("3. Hapus transaksi")
        print("0. Keluar")

        menu = input("Pilih menu: ").strip()

        if menu == "1":
            lihat(conn)
        elif menu == "2":
            tambah(conn)
        elif menu == "3":
            hapus(conn)
        elif menu == "0":
            print("Terima kasih!")
            break
        else:
            print("Menu tidak valid.")

    conn.close()


if __name__ == "__main__":
    main()