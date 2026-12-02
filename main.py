"""
Program Utama - Dikerjakan oleh Anggota 4
Tugas: menampilkan menu dan menghubungkan semua modul.
Jalankan dengan: python main.py
"""
from database.database import koneksi
from src.transaksi import tambah, hapus
from src.laporan import riwayat, ringkasan
from src.eksport_excel import ekspor_cli


def buka_gui(conn):
    from src.gui import jalankan_gui  # diimpor saat dibutuhkan agar menu terminal tetap ringan
    print("Membuka tampilan GUI... (tutup jendela untuk kembali ke menu)")
    jalankan_gui()


def main():
    conn = koneksi()
    menu = {
        "1": tambah,
        "2": riwayat,
        "3": ringkasan,
        "4": hapus,
        "5": ekspor_cli,
        "6": buka_gui,
    }
    while True:
        print("\n=== APLIKASI KEUANGAN PRIBADI ===")
        print("1. Tambah transaksi\n2. Lihat riwayat\n3. Ringkasan saldo\n4. Hapus transaksi")
        print("5. Ekspor ke Excel\n6. Buka tampilan GUI\n0. Keluar")
        pilih = input("Pilih menu: ").strip()
        if pilih == "0":
            print("Terima kasih!")
            break
        aksi = menu.get(pilih)
        if aksi:
            aksi(conn)
        else:
            print("Menu tidak tersedia.")
    conn.close()


if __name__ == "__main__":
    main()