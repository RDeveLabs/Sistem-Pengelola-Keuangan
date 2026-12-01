"""
Modul Utilitas - Dikerjakan oleh Anggota 4
Tugas: fungsi bantu (format rupiah dan validasi input angka).
"""


def rupiah(n):
    """Format angka menjadi Rp 1.500.000 (negatif: -Rp 1.500.000)."""
    teks = f"Rp {abs(n):,}".replace(",", ".")
    return f"-{teks}" if n < 0 else teks


def input_angka(pesan):
    """Minta input angka bulat positif sampai valid."""
    while True:
        teks = input(pesan).strip().replace(".", "")
        try:
            nilai = int(teks)
        except ValueError:
            print("Masukkan angka yang valid.")
            continue

        if nilai > 0:
            return nilai
        print("Jumlah harus lebih dari 0.")


def main():
    print("===== DEMO MODUL UTILITAS =====")

    print("\n--- Tes fungsi rupiah ---")
    for contoh in (0, 500, 15000, 1500000, -250000):
        print(f"{contoh:>10} -> {rupiah(contoh)}")

    print("\n--- Tes fungsi input_angka ---")
    print("Coba ketik huruf, 0, atau angka negatif dulu untuk melihat validasinya.")
    jumlah = input_angka("Masukkan jumlah (Rp): ")
    print(f"Angka yang diterima: {jumlah}")
    print(f"Format rupiah      : {rupiah(jumlah)}")


if __name__ == "__main__":
    main()