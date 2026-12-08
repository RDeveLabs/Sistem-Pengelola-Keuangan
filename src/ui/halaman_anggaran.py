"""Halaman anggaran per kategori."""
from datetime import date, datetime
from functools import partial

import flet as ft

from config import GREEN, RED, SOFT
from layanan import database as db
from ui import komponen
from ui.komponen import isian, pilih_kategori, teks, tombol
from utils import angka, rupiah

def buat(page, muat):
    pesan = partial(komponen.pesan, page)
    konfirmasi = partial(komponen.konfirmasi, page)

    # ---------- anggaran ----------
    bulan = isian("YYYY-MM", value=date.today().strftime("%Y-%m"), on_change=lambda: muat())
    (kotak_ang, ambil_ang, atur_ang), ang_jml = pilih_kategori(), isian("Batas (Rp)")
    list_ang = ft.Column(spacing=14)

    def simpan_ang():
        try:
            datetime.strptime(bulan.value, "%Y-%m")
            n, k = angka(ang_jml.value), ambil_ang()
            if not k:
                raise ValueError
        except ValueError:
            return pesan("Isi bulan (YYYY-MM), kategori, dan batas")
        db.simpan_anggaran(bulan.value, k, n)
        ang_jml.value = ""
        atur_ang()
        muat()

    anggaran = ft.Column([bulan, kotak_ang, ang_jml, tombol("Simpan anggaran", simpan_ang, utama=True), list_ang],
                         visible=False)

    def segarkan():
        list_ang.controls = []
        for k, batas, pakai in db.daftar_anggaran(bulan.value):
            def buang_ang(k=k):
                konfirmasi(f"Hapus anggaran {k}?", lambda: (db.hapus_anggaran(bulan.value, k), muat()))

            list_ang.controls.append(ft.Column([
                ft.Row([teks(f"{k}: {rupiah(pakai)} / {rupiah(batas)}", expand=True),
                        ft.IconButton(ft.Icons.DELETE_OUTLINE, on_click=lambda _, f=buang_ang: f())]),
                ft.ProgressBar(value=min(pakai / batas, 1), bar_height=10, border_radius=5,
                               color=RED if pakai >= batas * 0.8 else GREEN, bgcolor=SOFT)]))

    return anggaran, segarkan
