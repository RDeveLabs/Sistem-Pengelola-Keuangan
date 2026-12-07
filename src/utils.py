"""
Modul Utilitas - Dikerjakan oleh Anggota 4
Tugas: fungsi bantu (format rupiah dan validasi input angka).
"""


def rupiah(n):
    return "Rp {:,}".format(n).replace(",", ".")


def input_angka(pesan):
    while True:
        try:
            nilai = int(input(pesan))
            if nilai > 0:
                return nilai
            print("Jumlah harus lebih dari 0.")
        except ValueError:
            print("Masukkan angka yang valid.")