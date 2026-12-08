"""Warna, daftar kategori, dan pengaturan periode."""

INK, MUTED, BLUE, SOFT, GARIS = "#21295C", "#6B7C93", "#1B3B6F", "#EEF3F8", "#D5DEE8"
RED, GREEN = "#C85A48", "#1C7293"
BLN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
PERIODE = {
    "Harian": (lambda t: t, 14),
    "Bulanan": (lambda t: t[:7], 12),
    "6 Bulanan": (lambda t: f"{t[:4]}-S{1 if int(t[5:7]) <= 6 else 2}", 6),
    "Tahunan": (lambda t: t[:4], 6),
}

KATEGORI = ["Gajian", "Bonus", "Freelance", "Kebutuhan Pokok", "Transportasi", "Tagihan",
            "Kesehatan", "Hiburan", "Lainnya"]
