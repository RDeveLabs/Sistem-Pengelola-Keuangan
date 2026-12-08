"""Widget kecil yang dipakai berulang."""
import flet as ft

from config import BLUE, INK, KATEGORI, SOFT

def teks(isi, ukuran=13, warna=INK, tebal=False, **kw):
    return ft.Text(isi, size=ukuran, color=warna, font_family="PB" if tebal else "P", **kw)


def isian(petunjuk, **kw):
    return ft.TextField(hint_text=petunjuk, filled=True,
                        border=ft.OutlineInputBorder(border_radius=15, side=ft.BorderSide(width=0, color=SOFT)),
                        fill_color=SOFT, text_size=13, **kw)


def tombol(isi, aksi, bgcolor=BLUE, utama=False, **kw):
    return ft.Button(isi, on_click=aksi, elevation=0, height=40,
                     bgcolor=bgcolor if utama else SOFT, color="white" if utama else INK, **kw)


def pilihan(nilai, aksi):
    return ft.SegmentedButton(segments=[ft.Segment(value=v, label=v) for v in nilai],
                              selected=[nilai[0]], on_change=aksi, show_selected_icon=False)

def pilih_kategori():
    """Dropdown kategori; kolom ketik muncul hanya jika memilih Lainnya."""
    lain = isian("Tulis kategori sendiri", visible=False)

    def berubah():
        lain.visible = menu.value == "Lainnya"
        lain.page.update()

    menu = ft.Dropdown(hint_text="Pilih kategori", options=[ft.DropdownOption(key=k, text=k) for k in KATEGORI],
                       on_select=berubah, filled=True, fill_color=SOFT, border_radius=15, border_width=0,
                       text_size=13, expand=True)

    def ambil():
        return ((lain.value or "").strip() if menu.value == "Lainnya" else menu.value) or ""

    def atur(nilai=""):
        cocok = next((k for k in KATEGORI if k.lower() == nilai.lower()), None)
        menu.value = cocok or ("Lainnya" if nilai else None)
        lain.value = "" if cocok else nilai
        lain.visible = menu.value == "Lainnya"

    return ft.Column([ft.Row([menu]), lain], horizontal_alignment=ft.CrossAxisAlignment.STRETCH), ambil, atur

def baris_tabel(tgl, kat, cat, jml, **kw):
    return ft.Container(ft.Row([ft.Container(tgl, width=84), ft.Container(kat, expand=2),
                                ft.Column([cat], expand=3), jml]),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=10), **kw)

def pesan(page, isi):
    page.show_dialog(ft.SnackBar(ft.Text(isi)))

def konfirmasi(page, isi, aksi):
    def ya():
        page.pop_dialog()
        aksi()

    page.show_dialog(ft.AlertDialog(title=teks(isi, 15), actions=[
        ft.TextButton("Batal", on_click=lambda: page.pop_dialog()),
        ft.TextButton("Hapus", on_click=ya)]))
