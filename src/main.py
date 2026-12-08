from datetime import date, datetime

import flet as ft
import flet.canvas as cv

import data
from data import query, rupiah

INK, MUTED, BLUE, SOFT, GARIS = "#21295C", "#6B7C93", "#1B3B6F", "#EEF3F8", "#D5DEE8"
RED, GREEN = "#C85A48", "#1C7293"
BLN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
PERIODE = {
    "Harian": (lambda t: t, 14),
    "Bulanan": (lambda t: t[:7], 12),
    "6 Bulanan": (lambda t: f"{t[:4]}-S{1 if int(t[5:7]) <= 6 else 2}", 6),
    "Tahunan": (lambda t: t[:4], 6),
}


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


KATEGORI = ["Gajian", "Bonus", "Freelance", "Kebutuhan Pokok", "Transportasi", "Tagihan",
            "Kesehatan", "Hiburan", "Lainnya"]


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


def baris_tabel(tgl, kat, cat, jml, **kw):
    return ft.Container(ft.Row([ft.Container(tgl, width=84), ft.Container(kat, expand=2),
                                ft.Column([cat], expand=3), jml]),
                        padding=ft.Padding.symmetric(horizontal=12, vertical=10), **kw)


def main(page: ft.Page):
    page.title = "Keuangan Pribadi"
    page.fonts = {"P": "fonts/Poppins-Regular.ttf", "PB": "fonts/Poppins-Bold.ttf"}
    page.theme = ft.Theme(color_scheme_seed=BLUE, font_family="P")
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "white"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    terpilih = set()

    def pesan(isi):
        page.show_dialog(ft.SnackBar(ft.Text(isi)))

    def konfirmasi(isi, aksi):
        def ya():
            page.pop_dialog()
            aksi()

        page.show_dialog(ft.AlertDialog(title=teks(isi, 15), actions=[
            ft.TextButton("Batal", on_click=lambda: page.pop_dialog()),
            ft.TextButton("Hapus", on_click=ya)]))

    # ---------- form (dipakai untuk tambah dan edit) ----------
    def buat_form(awal=None):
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
                n = data.angka(jumlah.value)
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

    isi_form, nilai_form, kosongkan_form = buat_form()

    def simpan():
        v = nilai_form()
        if v:
            query("INSERT INTO transaksi (tanggal,jenis,kategori,jumlah,catatan) VALUES (?,?,?,?,?)", v)
            kosongkan_form()
            muat()

    def edit():
        if len(terpilih) != 1:
            return pesan("Pilih satu transaksi untuk diedit")
        idt = next(iter(terpilih))
        kontrol, nilai, _ = buat_form(query("SELECT * FROM transaksi WHERE id=?", (idt,))[0])

        def perbarui():
            v = nilai()
            if v:
                query("UPDATE transaksi SET tanggal=?,jenis=?,kategori=?,jumlah=?,catatan=? WHERE id=?",
                      (*v, idt))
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
            query("DELETE FROM transaksi WHERE id=?", (i,))
        terpilih.clear()
        muat()

    def hapus():
        if not terpilih:
            return pesan("Klik dulu transaksi yang akan dihapus")
        konfirmasi(f"Hapus {len(terpilih)} transaksi?", buang)

    async def ekspor():
        isi = data.excel(query("SELECT * FROM transaksi ORDER BY tanggal,id"))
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

    # ---------- anggaran ----------
    bulan = isian("YYYY-MM", value=date.today().strftime("%Y-%m"), on_change=lambda: muat())
    (kotak_ang, ambil_ang, atur_ang), ang_jml = pilih_kategori(), isian("Batas (Rp)")
    list_ang = ft.Column(spacing=14)

    def hapus_ang(b, k):
        query("DELETE FROM anggaran WHERE bulan=? AND LOWER(kategori)=LOWER(?)", (b, k))

    def simpan_ang():
        try:
            datetime.strptime(bulan.value, "%Y-%m")
            n, k = data.angka(ang_jml.value), ambil_ang()
            if not k:
                raise ValueError
        except ValueError:
            return pesan("Isi bulan (YYYY-MM), kategori, dan batas")
        hapus_ang(bulan.value, k)
        query("INSERT INTO anggaran VALUES (?,?,?)", (bulan.value, k, n))
        ang_jml.value = ""
        atur_ang()
        muat()

    anggaran = ft.Column([bulan, kotak_ang, ang_jml, tombol("Simpan anggaran", simpan_ang, True), list_ang],
                         visible=False)

    # ---------- muat ulang ----------
    saldo, masuk_t, keluar_t = teks("", 26, INK, True), teks("", 26, GREEN, True), teks("", 26, RED, True)
    status = teks("", 12, MUTED)

    def muat():
        semua = query("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC")
        masuk = sum(r[4] for r in semua if r[2] == "pemasukan")
        keluar = sum(r[4] for r in semua if r[2] == "pengeluaran")
        saldo.value, masuk_t.value, keluar_t.value = rupiah(masuk - keluar), rupiah(masuk), rupiah(keluar)
        status.value = ("Surplus" if masuk >= keluar else "Defisit") if semua else "Belum ada transaksi"
        q = (cari.value or "").lower()
        cocok = [r for r in semua if q in f"{r[3]} {r[5] or ''}".lower()]
        hp = (page.width or 1000) < 600
        kepala.visible = not hp
        menu.width = min(390, (page.width or 1000) - 48)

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
        gambar(semua)
        list_ang.controls = []
        for k, batas, pakai in query(
                "SELECT a.kategori, a.jumlah, COALESCE(SUM(t.jumlah),0) FROM anggaran a LEFT JOIN transaksi t "
                "ON t.jenis='pengeluaran' AND LOWER(t.kategori)=LOWER(a.kategori) AND substr(t.tanggal,1,7)=a.bulan "
                "WHERE a.bulan=? GROUP BY a.kategori, a.jumlah", (bulan.value,)):
            def buang_ang(k=k):
                konfirmasi(f"Hapus anggaran {k}?", lambda: (hapus_ang(bulan.value, k), muat()))

            list_ang.controls.append(ft.Column([
                ft.Row([teks(f"{k}: {rupiah(pakai)} / {rupiah(batas)}", expand=True),
                        ft.IconButton(ft.Icons.DELETE_OUTLINE, on_click=lambda _, f=buang_ang: f())]),
                ft.ProgressBar(value=min(pakai / batas, 1), bar_height=10, border_radius=5,
                               color=RED if pakai >= batas * 0.8 else GREEN, bgcolor=SOFT)]))
        page.update()

    # ---------- tata letak (otomatis menyesuaikan layar HP) ----------
    halaman = [transaksi, analisis, anggaran]
    nama_halaman = ["Transaksi", "Analisis", "Anggaran"]

    def pindah():
        for n, h in zip(nama_halaman, halaman):
            h.visible = n == menu.selected[0]
        page.update()

    menu = pilihan(nama_halaman, pindah)
    menu.width = 390
    form = ft.Column([teks("Transaksi baru", 15, tebal=True), *isi_form,
                      tombol("Simpan", simpan, utama=True)],
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH, col={"xs": 12, "md": 3})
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
