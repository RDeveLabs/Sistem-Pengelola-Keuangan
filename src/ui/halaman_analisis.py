"""Halaman analisis: grafik batang, garis, dan kategori terbesar."""
import flet as ft
import flet.canvas as cv

from config import BLN, BLUE, GARIS, GREEN, MUTED, PERIODE, RED, SOFT
from ui.komponen import pilihan, teks
from utils import rupiah

def grafik_garis(label, nilai, puncak):
    lebar, tinggi, kiri = max(len(label) * 62, 300), 190, 46
    jarak = (lebar - kiri - 20) / max(len(label) - 1, 1)
    kecil = ft.TextStyle(size=10, color=MUTED)
    bentuk = []
    for i in range(5):
        y = 10 + i * 40
        n = puncak * (4 - i) / 4
        singkat = f"{n / 1e6:.1f}jt" if n >= 1e6 else f"{n / 1e3:.0f}rb"
        bentuk += [cv.Line(kiri, y, lebar, y, ft.Paint(color=GARIS, stroke_width=1)),
                   cv.Text(0, y - 7, singkat, kecil)]
    for j, warna in enumerate((GREEN, RED)):
        titik = [(kiri + 8 + i * jarak, 170 - v[j] / puncak * 160) for i, v in enumerate(nilai)]
        bentuk += [cv.Line(*a, *b, ft.Paint(color=warna, stroke_width=3)) for a, b in zip(titik, titik[1:])]
        bentuk += [cv.Circle(x, y, 4, ft.Paint(color=warna)) for x, y in titik]
    bentuk += [cv.Text(kiri - 8 + i * jarak, 176, t, kecil) for i, t in enumerate(label)]
    return ft.Row([cv.Canvas(bentuk, width=lebar + 24, height=tinggi)], scroll=ft.ScrollMode.AUTO)

def buat(page, muat):
    # ---------- analisis ----------
    periode = pilihan(list(PERIODE), lambda: muat())
    periode.selected = ["Bulanan"]
    bentuk_grafik = pilihan(["Batang", "Garis"], lambda: muat())
    grafik = ft.Column(spacing=12)
    analisis = ft.Column([periode, bentuk_grafik, grafik], visible=False)

    def gambar(semua):
        mode = periode.selected[0]
        kunci, batas = PERIODE[mode]
        kunci_list = sorted({kunci(r[1]) for r in semua})[-batas:]
        nilai = [[sum(r[4] for r in semua if kunci(r[1]) == k and r[2] == j)
                  for j in ("pemasukan", "pengeluaran")] for k in kunci_list]
        puncak = max((max(v) for v in nilai), default=1)

        def nama(k):
            if mode == "Harian":
                return f"{k[8:10]}/{k[5:7]}"
            if mode == "Bulanan":
                return f"{BLN[int(k[5:7]) - 1]} {k[2:4]}"
            return k.replace("-", " ")

        kolom = [ft.Column([
            ft.Row([ft.Container(width=14, height=n / puncak * 180, bgcolor=w, border_radius=7,
                                 tooltip=rupiah(n)) for n, w in zip(v, (GREEN, RED))],
                   spacing=4, vertical_alignment=ft.CrossAxisAlignment.END, height=180),
            teks(nama(k), 10, MUTED)], horizontal_alignment=ft.CrossAxisAlignment.CENTER, width=62)
            for k, v in zip(kunci_list, nilai)]
        per = {}
        for r in semua:
            if r[2] == "pengeluaran" and kunci(r[1]) in kunci_list:
                per[r[3]] = per.get(r[3], 0) + r[4]
        grafik.controls = [
            teks("Biru: pemasukan, merah: pengeluaran" if semua else "Belum ada data", 12, MUTED),
            ft.Row(kolom, scroll=ft.ScrollMode.AUTO) if bentuk_grafik.selected[0] == "Batang"
            else grafik_garis([nama(k) for k in kunci_list], nilai, puncak or 1), ft.Divider(color=GARIS)]
        for k, n in sorted(per.items(), key=lambda x: -x[1])[:4]:
            grafik.controls.append(ft.Column([
                ft.Row([teks(k), teks(rupiah(n), 12, MUTED)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.ProgressBar(value=n / max(per.values()), bar_height=10, border_radius=5,
                               color=BLUE, bgcolor=SOFT)], spacing=4))

    return analisis, gambar
