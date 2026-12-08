"""Titik masuk: menyusun halaman. Jalankan dengan `flet run`."""
import flet as ft

from config import BLUE, GARIS, GREEN, INK, MUTED, RED
from layanan import database as db
from ui import halaman_analisis, halaman_anggaran, halaman_transaksi
from ui.form_transaksi import panel_tambah
from ui.komponen import pilihan, teks
from utils import rupiah

def main(page: ft.Page):
    page.title = "Keuangan Pribadi"
    page.fonts = {"P": "fonts/Poppins-Regular.ttf", "PB": "fonts/Poppins-Bold.ttf"}
    page.theme = ft.Theme(color_scheme_seed=BLUE, font_family="P")
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "white"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO

    saldo, masuk_t, keluar_t = teks("", 26, INK, True), teks("", 26, GREEN, True), teks("", 26, RED, True)
    status = teks("", 12, MUTED)

    def muat():
        semua = db.semua_transaksi()
        masuk = sum(r[4] for r in semua if r[2] == "pemasukan")
        keluar = sum(r[4] for r in semua if r[2] == "pengeluaran")
        saldo.value, masuk_t.value, keluar_t.value = rupiah(masuk - keluar), rupiah(masuk), rupiah(keluar)
        status.value = ("Surplus" if masuk >= keluar else "Defisit") if semua else "Belum ada transaksi"
        menu.width = min(390, (page.width or 1000) - 48)
        isi_transaksi(semua)
        isi_analisis(semua)
        isi_anggaran()
        page.update()

    transaksi, isi_transaksi = halaman_transaksi.buat(page, muat)
    analisis, isi_analisis = halaman_analisis.buat(page, muat)
    anggaran, isi_anggaran = halaman_anggaran.buat(page, muat)

    # ---------- tata letak (otomatis menyesuaikan layar HP) ----------
    halaman = [transaksi, analisis, anggaran]
    nama_halaman = ["Transaksi", "Analisis", "Anggaran"]

    def pindah():
        for n, h in zip(nama_halaman, halaman):
            h.visible = n == menu.selected[0]
        page.update()

    menu = pilihan(nama_halaman, pindah)
    menu.width = 390
    form = panel_tambah(page, muat)
    page.add(ft.SafeArea(ft.Column([
        ft.Row([teks("Keuangan Pribadi", 22, tebal=True), menu], wrap=True,
               alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.ResponsiveRow([ft.Column([teks(j, 12, MUTED), w], spacing=0, col={"xs": 12, "sm": 4})
                          for j, w in (("Saldo", saldo), ("Pemasukan", masuk_t), ("Pengeluaran", keluar_t))]),
        status, ft.Divider(color=GARIS),
        ft.ResponsiveRow([form, ft.Container(ft.Column(halaman, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), col={"xs": 12, "md": 9},
                                             padding=ft.Padding.only(left=12))], spacing=20),
    ], horizontal_alignment=ft.CrossAxisAlignment.STRETCH)))
    page.on_resize = lambda: muat()
    muat()

ft.run(main)
