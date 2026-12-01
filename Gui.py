"""
KeuanganKu — GUI aplikasi keuangan pribadi berbasis Tkinter.
Jalankan dengan: python gui.py
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

from database import koneksi
from utils import rupiah
from eksport_excel import ekspor_excel

# Palet sesuai referensi pengguna
BG = "#F8F5EC"
SURFACE = "#FFFFFF"
INK = "#3C1720"
MUTED = "#8D7772"
PRIMARY = "#8E1523"
TANGERINE = "#CE4F2F"
ACCENT = "#E29B6A"
SOFT = "#F3B6B6"
PALE = "#FFF3F0"
BORDER = "#EEE3DD"
GREEN = "#43846B"
GREEN_SOFT = "#E8F4EC"
RED_SOFT = "#FBE9E7"


class AplikasiKeuangan(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KeuanganKu | Keuangan Pribadi")
        self.geometry("1180x820")
        self.minsize(980, 700)
        self.configure(bg=BG)
        self.conn = koneksi()
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS anggaran ("
            "bulan TEXT NOT NULL, kategori TEXT NOT NULL, jumlah INTEGER NOT NULL, "
            "PRIMARY KEY (bulan, kategori))"
        )
        self.conn.commit()
        self.semua_data = []
        self._hover_jobs = {}
        self._atur_style()
        self._bangun_tata_letak()
        self.muat_data()
        self.protocol("WM_DELETE_WINDOW", self.tutup)

    def _atur_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE,
                        foreground=INK, rowheight=39, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=PALE, foreground=MUTED,
                        font=("Segoe UI", 8, "bold"), relief="flat", padding=(9, 12))
        style.map("Treeview", background=[("selected", "#F9E5E2")],
                  foreground=[("selected", INK)])
        style.configure("Vertical.TScrollbar", background=SOFT, troughcolor=SURFACE,
                        bordercolor=SURFACE, arrowsize=12)
        style.configure("TCombobox", padding=8, fieldbackground=SURFACE,
                        background=SURFACE, foreground=INK)
        style.configure("TEntry", padding=8, fieldbackground=SURFACE)

    def _bangun_tata_letak(self):
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)
        self._buat_sidebar()
        self.main = tk.Frame(self.body, bg=BG)
        self.main.pack(side="left", fill="both", expand=True, padx=(26, 28), pady=22)
        self._buat_header()
        self._buat_kartu_ringkasan()
        self._buat_konten()

    def _buat_sidebar(self):
        side = tk.Frame(self.body, bg=SURFACE, width=184,
                        highlightbackground=BORDER, highlightthickness=1)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        logo_line = tk.Frame(side, bg=SURFACE)
        logo_line.pack(fill="x", padx=16, pady=(23, 28))
        logo = tk.Label(logo_line, text="▣", bg=PRIMARY, fg="white",
                        font=("Segoe UI", 15, "bold"), width=2, height=1)
        logo.pack(side="left", padx=(0, 9))
        brand = tk.Frame(logo_line, bg=SURFACE)
        brand.pack(side="left")
        tk.Label(brand, text="KeuanganKu", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(brand, text="Keuangan Pribadi", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        tk.Label(side, text="MENU", bg=SURFACE, fg="#A89791",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=17, pady=(0, 8))
        self.nav_buttons = {}
        for key, label, icon, callback in [
            ("Ringkasan", "Ringkasan", "⌂", self._nav_ringkasan),
            ("Transaksi", "Transaksi", "☷", self._nav_transaksi),
            ("Laporan", "Laporan", "▥", self._nav_laporan),
            ("Anggaran", "Anggaran", "◎", self._nav_anggaran),
        ]:
            btn = tk.Button(side, text=f"{icon}   {label}", command=None,
                            anchor="w", bg=PALE if key == "Ringkasan" else SURFACE,
                            fg=PRIMARY if key == "Ringkasan" else MUTED,
                            activebackground=PALE, activeforeground=PRIMARY,
                            relief="flat", bd=0, padx=14, pady=10,
                            font=("Segoe UI", 9, "bold" if key == "Ringkasan" else "normal"),
                            cursor="hand2")
            btn.pack(fill="x", padx=9, pady=2)
            btn.configure(command=lambda b=btn, cb=callback: self._klik_beranimasi(b, cb))
            self.nav_buttons[key] = btn
        tk.Frame(side, bg=SURFACE).pack(fill="both", expand=True)
        tip = tk.Frame(side, bg=PALE, highlightbackground="#F7E6E1", highlightthickness=1)
        tip.pack(fill="x", padx=10, pady=14)
        tk.Label(tip, text="Tips hari ini", bg=PALE, fg=PRIMARY,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10, pady=(9, 3))
        tk.Label(tip, text="Catat pengeluaran kecil sekalipun agar arus kas tetap terpantau.",
                 bg=PALE, fg=MUTED, wraplength=142, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=10, pady=(0, 10))

    def _buat_header(self):
        row = tk.Frame(self.main, bg=BG)
        row.pack(fill="x", pady=(0, 21))
        kiri = tk.Frame(row, bg=BG)
        kiri.pack(side="left", fill="x", expand=True)
        tk.Label(kiri, text=f"●  {date.today().strftime('%B %Y').upper()}",
                 bg=BG, fg=ACCENT, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 5))
        tk.Label(kiri, text="Ruang kendali keuangan", bg=BG, fg=INK,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(kiri, text="Catat transaksi dan pantau kondisi keuanganmu dengan mudah.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        kanan = tk.Frame(row, bg=BG)
        kanan.pack(side="right", anchor="n", pady=(22, 0))
        self.tombol(kanan, f"▦  {date.today().strftime('%d %b %Y')}",
                    lambda: self._ubah_status("Tanggal transaksi dapat diatur pada kolom tanggal."),
                    SURFACE, INK).pack(side="left", padx=(0, 9))
        self.tombol(kanan, "＋  Tambah transaksi", self._fokus_form,
                    PRIMARY, "#FFFFFF").pack(side="left")

    def _buat_kartu_ringkasan(self):
        row = tk.Frame(self.main, bg=BG)
        row.pack(fill="x", pady=(0, 18))
        self.var_masuk = tk.StringVar(value="Rp 0")
        self.var_keluar = tk.StringVar(value="Rp 0")
        self.var_saldo = tk.StringVar(value="Rp 0")
        self.var_masuk_count = tk.StringVar(value="0 transaksi")
        self.var_keluar_count = tk.StringVar(value="0 transaksi")
        cards = [
            ("TOTAL PEMASUKAN", self.var_masuk, self.var_masuk_count, GREEN, "↗", SURFACE),
            ("TOTAL PENGELUARAN", self.var_keluar, self.var_keluar_count, TANGERINE, "↘", SURFACE),
            ("SALDO BERSIH", self.var_saldo, None, "#FFFFFF", "▣", PRIMARY),
        ]
        self.cards = []
        for i, (title, value, count, color, icon, fill) in enumerate(cards):
            card = tk.Frame(row, bg=fill, highlightbackground=BORDER if i < 2 else PRIMARY,
                            highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 8, 0))
            card.configure(padx=18, pady=16)
            top = tk.Frame(card, bg=fill)
            top.pack(fill="x")
            tk.Label(top, text=title, bg=fill,
                     fg="#F8DDDA" if i == 2 else MUTED,
                     font=("Segoe UI", 8, "bold")).pack(side="left")
            badge = tk.Label(top, text=icon, bg="#A33B45" if i == 2 else (GREEN_SOFT if i == 0 else RED_SOFT),
                             fg=color, font=("Segoe UI", 12, "bold"), padx=8, pady=3)
            badge.pack(side="right")
            tk.Label(card, textvariable=value, bg=fill, fg=color,
                     font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(13, 8))
            if count:
                tk.Label(card, textvariable=count, bg=GREEN_SOFT if i == 0 else RED_SOFT,
                         fg=color, font=("Segoe UI", 8, "bold"), padx=8, pady=3).pack(anchor="w")
            else:
                tk.Label(card, text="Saldo saat ini", bg=PRIMARY, fg="#F8DDDA",
                         font=("Segoe UI", 8)).pack(anchor="w")
                self._hiasan_gelombang(card)
            self.cards.append(card)
            self._pasang_efek_kartu(card)

    @staticmethod
    def _hiasan_gelombang(parent):
        canvas = tk.Canvas(parent, width=92, height=30, bg=PRIMARY,
                           highlightthickness=0, bd=0)
        canvas.place(relx=1.0, rely=1.0, anchor="se", x=-12, y=-10)
        canvas.create_line(2, 23, 16, 15, 27, 19, 41, 9, 55, 14, 72, 6, 88, 10,
                          fill="#F3B6B6", width=2, smooth=True)

    def _pasang_efek_kartu(self, card):
        card.bind("<Enter>", lambda _e, w=card: w.configure(highlightthickness=2,
                                                             highlightbackground=ACCENT if w.cget("bg") != PRIMARY else SOFT))
        card.bind("<Leave>", lambda _e, w=card: w.configure(highlightthickness=1,
                                                             highlightbackground=BORDER if w.cget("bg") != PRIMARY else PRIMARY))

    def _buat_konten(self):
        row = tk.Frame(self.main, bg=BG)
        row.pack(fill="both", expand=True)
        self.panel_form = tk.Frame(row, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        self.panel_form.pack(side="left", fill="y", padx=(0, 14))
        self.panel_form.configure(width=300)
        self.panel_form.pack_propagate(False)
        self._buat_form()
        self.panel_riwayat = tk.Frame(row, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        self.panel_riwayat.pack(side="left", fill="both", expand=True)
        self._buat_riwayat()

    def _buat_form(self):
        panel = self.panel_form
        tk.Label(panel, text="Tambah transaksi", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(17, 2))
        tk.Label(panel, text="Isi detail transaksi barumu", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 14))
        seg = tk.Frame(panel, bg=PALE, padx=3, pady=3)
        seg.pack(fill="x", padx=18, pady=(0, 16))
        self.var_jenis = tk.StringVar(value="pengeluaran")
        self.type_buttons = {}
        for jenis, label in (("pemasukan", "Pemasukan"), ("pengeluaran", "Pengeluaran")):
            b = tk.Button(seg, text=label, command=None,
                          relief="flat", bd=0, cursor="hand2", padx=6, pady=8,
                          font=("Segoe UI", 8, "bold"))
            b.pack(side="left", fill="x", expand=True)
            b.configure(command=lambda btn=b, j=jenis: self._klik_beranimasi(
                btn, lambda: self._pilih_jenis(j)))
            self.type_buttons[jenis] = b
        self._pilih_jenis("pengeluaran")

        self.var_kategori = tk.StringVar()
        self.var_jumlah = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=str(date.today()))
        self.var_catatan = tk.StringVar()
        self.entry_kategori = self._buat_field(panel, "Kategori", "mis. makan, transport", self.var_kategori)
        grid = tk.Frame(panel, bg=SURFACE)
        grid.pack(fill="x", padx=18)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        self._buat_field(grid, "Jumlah (Rp)", "Rp 0", self.var_jumlah, 0, 0)
        self._buat_field(grid, "Tanggal", "YYYY-MM-DD", self.var_tanggal, 0, 1)
        self._buat_field(panel, "Catatan (opsional)", "Tambahkan catatan...", self.var_catatan)
        tk.Frame(panel, bg=SURFACE).pack(fill="both", expand=True)
        self.submit_button = self.tombol(panel, "＋  Tambah transaksi", self.tambah,
                                         PRIMARY, "#FFFFFF", padx=12, pady=11)
        self.submit_button.pack(fill="x", padx=18, pady=(8, 5))
        tk.Label(panel, text="Tekan Ctrl + Enter untuk menyimpan cepat", bg=SURFACE,
                 fg="#B4A7A1", font=("Segoe UI", 8)).pack(pady=(3, 12))
        panel.bind_all("<Control-Return>", self._enter_tambah)

    def _buat_field(self, parent, label, placeholder, variable, row=None, column=None):
        cell = tk.Frame(parent, bg=SURFACE)
        if row is None:
            cell.pack(fill="x", padx=18, pady=(0, 11))
        else:
            cell.grid(row=row, column=column, sticky="ew", padx=(0 if column == 0 else 8, 0), pady=(0, 11))
        tk.Label(cell, text=label, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 5))
        entry = ttk.Entry(cell, textvariable=variable)
        entry.pack(fill="x", ipady=4)
        entry._placeholder = placeholder
        if not variable.get():
            entry.insert(0, placeholder)
            entry.configure(foreground="#B8AAA4")
        entry.bind("<FocusIn>", lambda _e, w=entry: self._hapus_placeholder(w))
        entry.bind("<FocusOut>", lambda _e, w=entry: self._pasang_placeholder(w))
        if variable is self.var_jumlah:
            entry.bind("<KeyRelease>", self._format_jumlah)
        return entry

    @staticmethod
    def _hapus_placeholder(entry):
        if entry.get() == getattr(entry, "_placeholder", None):
            entry.delete(0, "end")
            entry.configure(foreground=INK)

    @staticmethod
    def _pasang_placeholder(entry):
        if not entry.get().strip():
            entry.insert(0, entry._placeholder)
            entry.configure(foreground="#B8AAA4")

    def _format_jumlah(self, _event=None):
        # Biarkan masukan angka apa adanya agar tidak mengganggu posisi kursor.
        return

    def _pilih_jenis(self, jenis):
        self.var_jenis.set(jenis)
        for key, button in self.type_buttons.items():
            aktif = key == jenis
            button.configure(bg=PRIMARY if aktif else PALE,
                             fg="#FFFFFF" if aktif else MUTED,
                             activebackground=PRIMARY if aktif else PALE)

    def _buat_riwayat(self):
        top = tk.Frame(self.panel_riwayat, bg=SURFACE)
        top.pack(fill="x", padx=17, pady=(15, 10))
        title_area = tk.Frame(top, bg=SURFACE)
        title_area.pack(side="left", fill="x", expand=True)
        title_line = tk.Frame(title_area, bg=SURFACE)
        title_line.pack(anchor="w")
        tk.Label(title_line, text="Riwayat transaksi", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.status_label = tk.Label(title_line, text="● Siap", bg=GREEN_SOFT, fg=GREEN,
                                     font=("Segoe UI", 8, "bold"), padx=8, pady=3)
        self.status_label.pack(side="left", padx=(9, 0))
        tk.Label(title_area, text="Transaksi terbaru akan muncul di sini.", bg=SURFACE,
                 fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 0))
        actions = tk.Frame(top, bg=SURFACE)
        actions.pack(side="right", anchor="n")
        self.tombol(actions, "▣  Hapus terpilih", self.hapus, "#FFF4DF", "#936B22",
                    padx=9, pady=8).pack(side="left", padx=(0, 7))
        self.tombol(actions, "↓  Ekspor Excel", self.ekspor, PALE, PRIMARY,
                    padx=9, pady=8).pack(side="left")
        search_row = tk.Frame(self.panel_riwayat, bg=SURFACE)
        search_row.pack(fill="x", padx=17, pady=(0, 9))
        tk.Label(search_row, text="⌕", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 12)).pack(side="left", padx=(0, 5))
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_: self._render_tabel())
        search = ttk.Entry(search_row, textvariable=self.var_cari)
        search.pack(side="left", fill="x", expand=True)
        search.insert(0, "Cari kategori atau catatan...")
        search.configure(foreground="#B8AAA4")
        search.bind("<FocusIn>", lambda _e: self._bersihkan_cari(search))
        search.bind("<FocusOut>", lambda _e: self._pulihkan_cari(search))

        table_wrap = tk.Frame(self.panel_riwayat, bg=SURFACE)
        table_wrap.pack(fill="both", expand=True, padx=1, pady=(0, 1))
        cols = ("No", "id", "tanggal", "jenis", "kategori", "jumlah", "catatan")
        self.tabel = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="extended")
        headers = {"No": "NO", "id": "ID", "tanggal": "TANGGAL", "jenis": "JENIS",
                   "kategori": "KATEGORI", "jumlah": "JUMLAH", "catatan": "CATATAN"}
        widths = {"No": 36, "id": 40, "tanggal": 93, "jenis": 98,
                  "kategori": 105, "jumlah": 110, "catatan": 125}
        for name in cols:
            self.tabel.heading(name, text=headers[name])
            self.tabel.column(name, width=widths[name], anchor="w", stretch=(name in ("kategori", "catatan")))
        self.tabel.column("jumlah", anchor="e")
        self.tabel.tag_configure("pemasukan", foreground=GREEN)
        self.tabel.tag_configure("pengeluaran", foreground=TANGERINE)
        self.tabel.tag_configure("baru", background="#FFF4DF")
        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabel.bind("<Double-1>", self._detail_transaksi)
        self.footer_count = tk.StringVar(value="Menampilkan 0 transaksi")
        tk.Label(self.panel_riwayat, textvariable=self.footer_count, bg=SURFACE,
                 fg=MUTED, anchor="w", font=("Segoe UI", 8),
                 padx=17, pady=9).pack(fill="x", side="bottom")

    def tombol(self, parent, text, command, bg, fg, padx=13, pady=9):
        button = tk.Button(parent, text=text, command=None, bg=bg, fg=fg,
                           activebackground=bg, activeforeground=fg,
                           relief="flat", bd=0, cursor="hand2", padx=padx,
                           pady=pady, font=("Segoe UI", 8, "bold"))
        button._base_color = bg
        button._hover_color = self._campur(bg, SURFACE, 0.20)
        button._animasi_job = None
        button.configure(command=lambda b=button, cb=command: self._klik_beranimasi(b, cb))
        button.bind("<Enter>", lambda _e, b=button: self._animasi_warna(b, b._hover_color))
        button.bind("<Leave>", lambda _e, b=button: self._animasi_warna(b, b._base_color))
        return button

    def _klik_beranimasi(self, button, aksi):
        self._animasi_klik(button)
        aksi()

    def _animasi_klik(self, button):
        """Kilau singkat saat klik; warna dasar dipulihkan setelah pulse."""
        if not button.winfo_exists():
            return
        base = getattr(button, "_base_color", button.cget("bg"))
        highlight = self._campur(base, "#FFFFFF", 0.38)
        sequence = (highlight, base)
        def pulse(index=0):
            if index >= len(sequence) or not button.winfo_exists():
                return
            button.configure(bg=sequence[index])
            button.after(75, lambda: pulse(index + 1))
        pulse()

    @staticmethod
    def _campur(c1, c2, p):
        a = tuple(int(c1[i:i+2], 16) for i in (1, 3, 5))
        b = tuple(int(c2[i:i+2], 16) for i in (1, 3, 5))
        return "#%02x%02x%02x" % tuple(round(x + (y-x)*p) for x, y in zip(a, b))

    def _animasi_warna(self, widget, target):
        job = getattr(widget, "_animasi_job", None)
        if job:
            try:
                self.after_cancel(job)
            except tk.TclError:
                pass
        start = widget.cget("bg")
        a = tuple(int(start[i:i+2], 16) for i in (1, 3, 5))
        b = tuple(int(target[i:i+2], 16) for i in (1, 3, 5))
        step = [0]
        def frame():
            if not widget.winfo_exists():
                return
            step[0] += 1
            p = min(step[0] / 8, 1)
            color = "#%02x%02x%02x" % tuple(round(x + (y-x)*p) for x, y in zip(a, b))
            widget.configure(bg=color)
            if step[0] < 8:
                widget._animasi_job = self.after(16, frame)
            else:
                widget._animasi_job = None
        frame()

    @staticmethod
    def _bersihkan_cari(entry):
        if entry.get() == "Cari kategori atau catatan...":
            entry.delete(0, "end")
            entry.configure(foreground=INK)

    @staticmethod
    def _pulihkan_cari(entry):
        if not entry.get().strip():
            entry.insert(0, "Cari kategori atau catatan...")
            entry.configure(foreground="#B8AAA4")

    def _render_tabel(self):
        if not hasattr(self, "tabel"):
            return
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        query = self.var_cari.get().strip().lower()
        if query == "cari kategori atau catatan...":
            query = ""
        shown = [r for r in self.semua_data if not query or query in str(r[3]).lower() or query in str(r[5] or "").lower()]
        for no, r in enumerate(shown, 1):
            self.tabel.insert("", "end", values=(no, r[0], r[1], r[2].capitalize(),
                             r[3], rupiah(r[4]), r[5] or ""), tags=(r[2],))
        self.footer_count.set(f"Menampilkan {len(shown)} dari {len(self.semua_data)} transaksi")

    def muat_data(self):
        self.semua_data = self.conn.execute(
            "SELECT id, tanggal, jenis, kategori, jumlah, catatan "
            "FROM transaksi ORDER BY tanggal DESC, id DESC"
        ).fetchall()
        masuk = sum(r[4] for r in self.semua_data if r[2] == "pemasukan")
        keluar = sum(r[4] for r in self.semua_data if r[2] == "pengeluaran")
        self.var_masuk.set(rupiah(masuk))
        self.var_keluar.set(rupiah(keluar))
        self.var_saldo.set(rupiah(masuk - keluar))
        self.var_masuk_count.set(f"{sum(1 for r in self.semua_data if r[2] == 'pemasukan')} transaksi")
        self.var_keluar_count.set(f"{sum(1 for r in self.semua_data if r[2] == 'pengeluaran')} transaksi")
        self._render_tabel()

    def tambah(self):
        raw_amount = self.var_jumlah.get().strip().replace(".", "").replace(",", "")
        try:
            jumlah = int(raw_amount)
            if jumlah <= 0:
                raise ValueError
        except ValueError:
            self._set_status("Jumlah harus angka lebih dari nol", error=True)
            messagebox.showerror("Jumlah belum valid", "Masukkan nominal berupa angka lebih dari 0.")
            self.var_jumlah.set("")
            return
        tanggal = self.var_tanggal.get().strip() or str(date.today())
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError:
            self._set_status("Format tanggal perlu diperiksa", error=True)
            messagebox.showerror("Tanggal tidak valid", "Gunakan format YYYY-MM-DD, misalnya 2026-12-01.")
            return
        kategori = self.var_kategori.get().strip() or "lainnya"
        catatan = self.var_catatan.get().strip()
        self.conn.execute(
            "INSERT INTO transaksi (tanggal, jenis, kategori, jumlah, catatan) VALUES (?,?,?,?,?)",
            (tanggal, self.var_jenis.get(), kategori, jumlah, catatan),
        )
        self.conn.commit()
        self.var_kategori.set("")
        self.var_jumlah.set("")
        self.var_catatan.set("")
        self.muat_data()
        self._set_status(f"Transaksi {self.var_jenis.get()} berhasil disimpan")
        if self.tabel.get_children():
            first = self.tabel.get_children()[0]
            self.tabel.item(first, tags=("baru",))
            self.after(1200, self._pulihkan_tag_baru)

    def _kilau_tombol(self, button):
        colors = [PRIMARY, "#A42A34", "#B73A3D", PRIMARY]
        def pulse(i=0):
            if i >= len(colors) or not button.winfo_exists():
                return
            button.configure(bg=colors[i])
            self.after(55, lambda: pulse(i + 1))
        pulse()

    def _pulihkan_tag_baru(self):
        children = self.tabel.get_children()
        if children:
            r = self.tabel.item(children[0])["values"]
            kind = "pemasukan" if str(r[3]).lower() == "pemasukan" else "pengeluaran"
            self.tabel.item(children[0], tags=(kind,))

    def hapus(self):
        selected = self.tabel.selection()
        if not selected:
            self._set_status("Pilih transaksi pada tabel terlebih dahulu", error=True)
            messagebox.showwarning("Belum ada pilihan", "Pilih satu atau beberapa transaksi pada tabel.")
            return
        if not messagebox.askyesno("Konfirmasi hapus", f"Hapus {len(selected)} transaksi terpilih?"):
            return
        for item in selected:
            self.conn.execute("DELETE FROM transaksi WHERE id=?", (self.tabel.item(item)["values"][1],))
        self.conn.commit()
        self.muat_data()
        self._set_status(f"{len(selected)} transaksi berhasil dihapus")

    def ekspor(self):
        try:
            hasil = ekspor_excel(self.conn)
            self._set_status("File Excel berhasil diekspor")
            messagebox.showinfo("Ekspor berhasil", f"Data diekspor ke berkas:\n{hasil}")
        except Exception as exc:
            self._set_status("Ekspor gagal. Periksa modul atau lokasi file.", error=True)
            messagebox.showerror("Ekspor gagal", str(exc))

    def _detail_transaksi(self, _event=None):
        selected = self.tabel.selection()
        if not selected:
            return
        vals = self.tabel.item(selected[0])["values"]
        messagebox.showinfo("Detail transaksi",
            f"Tanggal: {vals[2]}\nJenis: {vals[3]}\nKategori: {vals[4]}\nJumlah: {vals[5]}\nCatatan: {vals[6]}")

    def _set_status(self, text, error=False):
        self.status_label.configure(text=f"● {text}", bg=RED_SOFT if error else GREEN_SOFT,
                                    fg=PRIMARY if error else GREEN)

    def _nav_active(self, key):
        for name, button in self.nav_buttons.items():
            active = name == key
            button.configure(bg=PALE if active else SURFACE,
                             fg=PRIMARY if active else MUTED,
                             font=("Segoe UI", 9, "bold" if active else "normal"))

    def _nav_ringkasan(self):
        self._nav_active("Ringkasan")
        self.main.focus_set()
        self._set_status("Ringkasan diperbarui")

    def _nav_transaksi(self):
        self._nav_active("Transaksi")
        self._fokus_form()
        self._set_status("Isi formulir di panel kiri untuk mencatat transaksi")

    def _nav_laporan(self):
        self._nav_active("Laporan")
        total_masuk = self.var_masuk.get()
        total_keluar = self.var_keluar.get()
        messagebox.showinfo("Ringkasan laporan",
            f"Total pemasukan: {total_masuk}\nTotal pengeluaran: {total_keluar}\nSaldo bersih: {self.var_saldo.get()}\n\nUntuk laporan lengkap, ekspor data ke Excel.")
        self._set_status("Ringkasan laporan dibuka")

    def _nav_anggaran(self):
        self._nav_active("Anggaran")
        self._buka_anggaran()
        self._set_status("Pengelola anggaran dibuka")

    def _buka_anggaran(self):
        bulan_default = date.today().strftime("%Y-%m")
        win = tk.Toplevel(self)
        win.title("Anggaran bulanan | KeuanganKu")
        win.geometry("760x560")
        win.minsize(650, 470)
        win.configure(bg=BG)
        win.transient(self)
        win.grab_set()

        header = tk.Frame(win, bg=PRIMARY)
        header.pack(fill="x")
        tk.Label(header, text="Anggaran bulanan", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=22, pady=(17, 2))
        tk.Label(header, text="Tetapkan batas pengeluaran per kategori dan pantau pemakaiannya.",
                 bg=PRIMARY, fg="#F8DDDA", font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 16))

        content = tk.Frame(win, bg=BG)
        content.pack(fill="both", expand=True, padx=18, pady=16)
        form = tk.Frame(content, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        form.pack(fill="x", pady=(0, 12))
        fields = tk.Frame(form, bg=SURFACE)
        fields.pack(fill="x", padx=14, pady=12)
        fields.columnconfigure(0, weight=2)
        fields.columnconfigure(1, weight=1)
        fields.columnconfigure(2, weight=1)
        tk.Label(fields, text="Kategori", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 5))
        tk.Label(fields, text="Batas anggaran (Rp)", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w", padx=8, pady=(0, 5))
        tk.Label(fields, text="Bulan", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=2, sticky="w", padx=(8, 0), pady=(0, 5))
        category_var = tk.StringVar()
        amount_var = tk.StringVar()
        month_var = tk.StringVar(value=bulan_default)
        category_entry = ttk.Entry(fields, textvariable=category_var)
        amount_entry = ttk.Entry(fields, textvariable=amount_var)
        month_entry = ttk.Entry(fields, textvariable=month_var)
        category_entry.grid(row=1, column=0, sticky="ew")
        amount_entry.grid(row=1, column=1, sticky="ew", padx=8)
        month_entry.grid(row=1, column=2, sticky="ew", padx=(8, 0))

        table_frame = tk.Frame(content, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        table_frame.pack(fill="both", expand=True)
        columns = ("kategori", "batas", "terpakai", "sisa", "progres")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10, selectmode="browse")
        for col, title, width in (
            ("kategori", "KATEGORI", 145), ("batas", "BATAS ANGGARAN", 125),
            ("terpakai", "TERPAKAI", 115), ("sisa", "SISA", 115), ("progres", "PEMAKAIAN", 105)
        ):
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="w" if col == "kategori" else "e")
        tree.tag_configure("aman", foreground=GREEN)
        tree.tag_configure("peringatan", foreground=TANGERINE)
        tree.tag_configure("lebih", foreground=PRIMARY)
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scroll.pack(side="right", fill="y", pady=5)

        status = tk.Label(content, text="Klik dua kali anggaran untuk mengubahnya.",
                          bg=BG, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        status.pack(fill="x", pady=(7, 0))

        def refresh():
            for item in tree.get_children():
                tree.delete(item)
            month = month_var.get().strip()
            if len(month) != 7 or month[4:5] != "-":
                status.configure(text="Format bulan harus YYYY-MM, misalnya 2026-12.", fg=PRIMARY)
                return
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                status.configure(text="Bulan tidak valid. Gunakan format YYYY-MM.", fg=PRIMARY)
                return
            budgets = self.conn.execute(
                "SELECT kategori, jumlah FROM anggaran WHERE bulan=? ORDER BY kategori COLLATE NOCASE", (month,)
            ).fetchall()
            for category, limit in budgets:
                spent = self.conn.execute(
                    "SELECT COALESCE(SUM(jumlah),0) FROM transaksi "
                    "WHERE jenis='pengeluaran' AND LOWER(kategori)=LOWER(?) AND tanggal LIKE ?",
                    (category, month + "%")
                ).fetchone()[0]
                remaining = limit - spent
                percent = round(spent * 100 / limit) if limit else 0
                tag = "lebih" if spent > limit else "peringatan" if percent >= 80 else "aman"
                tree.insert("", "end", values=(category, rupiah(limit), rupiah(spent),
                           rupiah(remaining), f"{percent}%"), tags=(tag,))
            status.configure(text=f"Anggaran bulan {month} · {len(budgets)} kategori. Klik dua kali baris untuk mengubah.", fg=MUTED)

        def save_budget():
            category = category_var.get().strip()
            month = month_var.get().strip()
            try:
                datetime.strptime(month, "%Y-%m")
                amount = int(amount_var.get().strip().replace(".", "").replace(",", ""))
                if amount <= 0 or not category:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Data anggaran belum valid",
                    "Isi kategori, bulan dengan format YYYY-MM, dan batas anggaran lebih dari 0.", parent=win)
                return
            exists = self.conn.execute(
                "SELECT 1 FROM anggaran WHERE bulan=? AND LOWER(kategori)=LOWER(?)", (month, category)
            ).fetchone()
            if exists:
                self.conn.execute("UPDATE anggaran SET jumlah=? WHERE bulan=? AND LOWER(kategori)=LOWER(?)",
                                  (amount, month, category))
            else:
                self.conn.execute("INSERT INTO anggaran (bulan,kategori,jumlah) VALUES (?,?,?)",
                                  (month, category, amount))
            self.conn.commit()
            amount_var.set("")
            category_var.set("")
            refresh()
            status.configure(text=f"Anggaran {category} tersimpan.", fg=GREEN)

        def load_selected(_event=None):
            selection = tree.selection()
            if not selection:
                return
            category = tree.item(selection[0])["values"][0]
            row = self.conn.execute("SELECT jumlah FROM anggaran WHERE bulan=? AND kategori=?",
                                    (month_var.get().strip(), category)).fetchone()
            if row:
                category_var.set(category)
                amount_var.set(str(row[0]))

        def delete_selected():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Pilih anggaran", "Pilih anggaran yang ingin dihapus.", parent=win)
                return
            category = tree.item(selection[0])["values"][0]
            if not messagebox.askyesno("Hapus anggaran", f"Hapus anggaran kategori {category}?", parent=win):
                return
            self.conn.execute("DELETE FROM anggaran WHERE bulan=? AND kategori=?",
                              (month_var.get().strip(), category))
            self.conn.commit()
            refresh()
            status.configure(text=f"Anggaran {category} dihapus.", fg=GREEN)

        tree.bind("<Double-1>", load_selected)
        month_entry.bind("<Return>", lambda _e: refresh())
        controls = tk.Frame(content, bg=BG)
        controls.pack(fill="x", pady=(11, 0))
        self.tombol(controls, "Simpan / perbarui", save_budget, PRIMARY, "#FFFFFF").pack(side="left")
        self.tombol(controls, "Hapus pilihan", delete_selected, SOFT, PRIMARY).pack(side="left", padx=8)
        self.tombol(controls, "Tutup", win.destroy, SURFACE, INK).pack(side="right")
        refresh()
        category_entry.focus_set()

    def _fokus_form(self):
        self.entry_kategori.focus_set()

    def _enter_tambah(self, _event=None):
        self.tambah()
        return "break"

    def tutup(self):
        try:
            self.conn.close()
        finally:
            self.destroy()


def jalankan_gui():
    AplikasiKeuangan().mainloop()


if __name__ == "__main__":
    jalankan_gui()
