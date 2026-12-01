"""
Program Utama - Dikerjakan oleh Anggota 4
Tugas: menampilkan menu dan menghubungkan semua modul.
Jalankan dengan: python main.py
"""
import sqlite3

from database import koneksi
from laporan import ringkasan, riwayat
from transaksi import hapus, tambah


def tampilkan_menu():
    print("\n=== APLIKASI KEUANGAN PRIBADI ===")
    print("1. Tambah transaksi")
    print("2. Lihat riwayat")
    print("3. Ringkasan saldo")
    print("4. Hapus transaksi")
    print("0. Keluar")


def main():
    conn = koneksi()
    menu = {"1": tambah, "2": riwayat, "3": ringkasan, "4": hapus}
    try:
        while True:
            tampilkan_menu()
            pilih = input("Pilih menu: ").strip()
            if pilih == "0":
                print("Terima kasih!")
                break
            aksi = menu.get(pilih)
            if aksi is None:
                print("Menu tidak tersedia.")
                continue
            try:
                aksi(conn)
            except (sqlite3.Error, ValueError) as e:
                print(f"Terjadi kesalahan: {e}")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()