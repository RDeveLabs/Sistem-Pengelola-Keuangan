"""Format dan validasi angka."""

def angka(teks):
    n = int((teks or "").replace("Rp", "").replace(".", "").replace(",", "").strip())
    if n <= 0:
        raise ValueError
    return n


def rupiah(n):
    return ("-" if n < 0 else "") + f"Rp {abs(n):,}".replace(",", ".")
