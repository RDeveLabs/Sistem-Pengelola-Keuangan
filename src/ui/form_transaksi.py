"""Form transaksi: panel tambah dan isian untuk edit."""
from datetime import date, datetime
from functools import partial

import flet as ft

from config import SOFT
from layanan import database as db
from ui import komponen
from ui.komponen import isian, pilih_kategori, pilihan, teks, tombol
from utils import angka

def buat_form(page, awal=None):
    pesan = partial(komponen.pesan, page)

    jenis = pilihan(["Pengeluaran", "Pemasukan"], None)
    jumlah = isian("Jumlah (Rp)", keyboard_type=ft.KeyboardType.NUMBER)
    kotak_kat, ambil_kat, atur_kat = pilih_kategori()
    catatan = isian("Catatan (opsional)")
    tanggal = teks(str(date.today()))
    if awal:
        _, tanggal.value, j, kat, n, cat = awal
        jenis.selected, jumlah.value, catatan.value = [j.capitalize()], str(n), cat or ""
        atur_kat(kat)

    def ganti_tanggal(e):
        if e.control.value:
            tanggal.value = e.control.value.astimezone().strftime("%Y-%m-%d")
            tanggal.update()

    def kalender():
        page.show_dialog(ft.DatePicker(value=datetime.fromisoformat(tanggal.value + "T12:00"),
                                       on_change=ganti_tanggal))

    def nilai():
        try:
            n = angka(jumlah.value)
        except ValueError:
            return pesan("Isi jumlah dengan angka lebih dari 0")
        if not ambil_kat():
            return pesan("Pilih atau tulis kategorinya")
        return (tanggal.value, jenis.selected[0].lower(), ambil_kat(), n, (catatan.value or "").strip())

    def kosongkan():
        jumlah.value = catatan.value = ""
        atur_kat()

    kontrol = [jenis, jumlah, kotak_kat, catatan, teks("Tanggal : "),
               ft.Button(tanggal, icon=ft.Icons.CALENDAR_MONTH, on_click=kalender, bgcolor=SOFT,
                         elevation=0, height=40)]
    return kontrol, nilai, kosongkan

def panel_tambah(page, muat):
    isi_form, nilai_form, kosongkan_form = buat_form(page)

    def simpan():
        v = nilai_form()
        if v:
            db.tambah_transaksi(v)
            kosongkan_form()
            muat()

    return ft.Column([teks("Transaksi baru", 15, tebal=True), *isi_form, tombol("Simpan", simpan, utama=True)],
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH, col={"xs": 12, "md": 3})
