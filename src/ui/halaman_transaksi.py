"""Halaman daftar transaksi: cari, edit, hapus, ekspor."""
from functools import partial

import flet as ft

from config import GARIS, GREEN, MUTED, RED, SOFT
from layanan import database as db
from layanan.ekspor import excel
from ui import komponen
from ui.form_transaksi import buat_form
from ui.komponen import baris_tabel, isian, teks, tombol
from utils import rupiah

def buat(page, muat):
    terpilih = set()
    pesan = partial(komponen.pesan, page)
    konfirmasi = partial(komponen.konfirmasi, page)

    def edit():
        if len(terpilih) != 1:
            return pesan("Pilih satu transaksi untuk diedit")
        idt = next(iter(terpilih))
        kontrol, nilai, _ = buat_form(page, db.ambil_transaksi(idt))

        def perbarui():
            v = nilai()
            if v:
                db.ubah_transaksi(idt, v)
                terpilih.clear()
                page.pop_dialog()
                muat()

        page.show_dialog(ft.AlertDialog(
            title=teks("Edit transaksi", 16, tebal=True), scrollable=True,
            content=ft.Column(kontrol, tight=True, width=300,
                              horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            actions=[ft.TextButton("Batal", on_click=lambda: page.pop_dialog()),
                     ft.TextButton("Simpan", on_click=perbarui)]))

    # ---------- transaksi ----------
    cari = isian("Cari kategori atau catatan...", prefix_icon=ft.Icons.SEARCH, on_change=lambda: muat())
    daftar = ft.ListView(height=380, spacing=0)
    info = teks("", 13, MUTED)

    def klik(e):
        terpilih.symmetric_difference_update({e.control.data})
        e.control.bgcolor = "#DCE9F5" if e.control.data in terpilih else None
        page.update()

    def buang():
        for i in terpilih:
            db.hapus_transaksi(i)
        terpilih.clear()
        muat()

    def hapus():
        if not terpilih:
            return pesan("Klik dulu transaksi yang akan dihapus")
        konfirmasi(f"Hapus {len(terpilih)} transaksi?", buang)

    async def ekspor():
        isi = excel(sorted(db.semua_transaksi(), key=lambda r: (r[1], r[0])))
        hasil = await ft.FilePicker().save_file(file_name="laporan_keuangan.xlsx", src_bytes=isi)
        if hasil or page.web:
            pesan("Laporan diekspor")
    
    kepala = baris_tabel(*(teks(x, 12, MUTED, True) for x in ("Tanggal", "Kategori", "Catatan", "Jumlah")),
                         bgcolor=SOFT, border_radius=14)
    transaksi = ft.Column([
        cari,
        ft.Row([
            info, 
            ft.Row([tombol("Edit", edit), tombol("Hapus", hapus, RED, utama=True), tombol("Ekspor Excel", ekspor)], wrap=True),
        ], wrap=True, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        kepala,
        daftar], horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def segarkan(semua):
        q = (cari.value or "").lower()
        cocok = [r for r in semua if q in f"{r[3]} {r[5] or ''}".lower()]
        hp = (page.width or 1000) < 600
        kepala.visible = not hp
        def baris(r):
            warna = GREEN if r[2] == "pemasukan" else RED
            uang = teks(("+ " if r[2] == "pemasukan" else "- ") + rupiah(r[4]), 12, warna, True)
            gaya = dict(data=r[0], on_click=klik, bgcolor="#DCE9F5" if r[0] in terpilih else None,
                        border=ft.Border.only(bottom=ft.BorderSide(1, GARIS)))
            if not hp:
                return baris_tabel(teks(r[1], 11, MUTED), teks(r[3]),
                                   teks(r[5] or "-", 12, MUTED, max_lines=2), uang, **gaya)
            return ft.Container(ft.Column([
                ft.Row([teks(r[3], expand=True), uang]),
                teks(f"{r[1]}  ·  {r[5] or '-'}", 11, MUTED)], spacing=2), padding=10, **gaya)

        daftar.controls = [baris(r) for r in cocok[:200]]
        info.value = f"Menampilkan {len(cocok[:200])} dari {len(semua)} transaksi. Klik untuk memilih."

    return transaksi, segarkan
