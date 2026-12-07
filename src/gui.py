"""
MyCLog's — GUI aplikasi keuangan pribadi berbasis Tkinter.
Jalankan dengan: python src/gui.py  atau  python -m src.gui
"""

import math
import os
import sys
import calendar
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import date, datetime

# Pastikan folder akar proyek ada di sys.path agar berjalan saat dijalankan langsung
_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from database.database import koneksi
from src.utils import rupiah
from src.eksport_excel import ekspor_excel

# Palet warna biru-navy
NAVY = "#21295C"
PRIMARY = "#1B3B6F"
TEAL = "#065A82"
CYAN = "#1C7293"
SLATE = "#9EB3C2"

BG = "#EEF3F8"
SURFACE = "#FFFFFF"
INK = NAVY
MUTED = "#5A6F86"
ACCENT = CYAN
SOFT = SLATE
PALE = "#E7F0F6"
ROW_ALT = "#F7FAFD"
ROW_HOVER = "#EEF5FB"
ROW_SEL = "#DCE9F5"
BORDER = "#CBD8E4"
CELL_BORDER = "#E3ECF3"
GREEN = TEAL
GREEN_SOFT = "#E2F1F6"
EXPENSE = "#C85A48"
RED_SOFT = "#FCECE9"

# Warna gradasi background utama
GRADIEN_ATAS = "#CFE0F2"
GRADIEN_BAWAH = "#EEF3F8"

FONT = "Poppins"

# Folder font yang dibundel bersama aplikasi: letakkan folder "fonts" sejajar dengan gui.py
FOLDER_APP = os.path.dirname(os.path.abspath(__file__))
# Font dicari di folder assets/fonts ATAU langsung di folder yang sama dengan gui.py
FOLDER_FONT = os.path.normpath(os.path.join(FOLDER_APP, "..", "assets", "fonts"))
KANDIDAT_FOLDER_FONT = (FOLDER_FONT, FOLDER_APP, os.getcwd())
BERKAS_FONT = ("Poppins-Regular.ttf", "Poppins-Bold.ttf")


def _cari_berkas_font():
    """Kembalikan daftar path font yang ditemukan (Regular & Bold), atau [] bila tidak lengkap."""
    for folder in KANDIDAT_FOLDER_FONT:
        jalur = [os.path.join(folder, nama) for nama in BERKAS_FONT]
        if all(os.path.isfile(j) for j in jalur):
            return jalur
    return []


def _poppins_tersedia():
    """Cek apakah font Poppins sudah dikenali Tk (memakai jendela Tk sementara)."""
    try:
        akar = tk.Tk()
        akar.withdraw()
        ada = "Poppins" in set(tkfont.families(akar))
        akar.destroy()
        return ada
    except Exception:
        return True


def _pasang_font_windows(jalur):
    """Pasang font untuk pengguna Windows saat ini (tanpa hak admin), lalu daftarkan."""
    import ctypes
    import shutil
    import winreg

    tujuan = os.path.join(
        os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
        "Microsoft", "Windows", "Fonts",
    )
    os.makedirs(tujuan, exist_ok=True)
    kunci = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, kunci) as k:
        for j in jalur:
            nama = os.path.basename(j)
            dst = os.path.join(tujuan, nama)
            if not os.path.exists(dst):
                shutil.copy2(j, dst)
            judul = "Poppins Bold (TrueType)" if "Bold" in nama else "Poppins Regular (TrueType)"
            winreg.SetValueEx(k, judul, 0, winreg.REG_SZ, dst)
            ctypes.windll.gdi32.AddFontResourceW(dst)
    # Beri tahu semua program bahwa daftar font berubah (WM_FONTCHANGE)
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 0x0002, 1000, None)


def _muat_font_poppins():
    """Pastikan Poppins tersedia untuk aplikasi.

    1) Muat dari folder 'fonts' khusus untuk proses ini.
    2) Jika Tk masih belum mengenalinya di Windows, pasang font untuk akun pengguna
       (tanpa admin) lalu cek ulang. Sekali terpasang, aplikasi berikutnya langsung memakainya.
    Harus dipanggil sebelum jendela utama Tk dibuat.
    """
    ada_berkas = _cari_berkas_font()
    if not ada_berkas:
        print(
            "[Font] Poppins-Regular.ttf dan Poppins-Bold.ttf tidak ditemukan. Taruh keduanya di:\n  "
            + "\n  ".join(KANDIDAT_FOLDER_FONT)
        )
        return
    try:
        if sys.platform.startswith("win"):
            import ctypes

            for j in ada_berkas:
                ctypes.windll.gdi32.AddFontResourceExW(j, 0x10, 0)  # FR_PRIVATE
        elif sys.platform.startswith("linux"):
            import ctypes
            import ctypes.util

            nama_lib = ctypes.util.find_library("fontconfig")
            if nama_lib:
                lib = ctypes.CDLL(nama_lib)
                lib.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
                for j in ada_berkas:
                    lib.FcConfigAppFontAddFile(None, j.encode("utf-8"))
    except Exception as exc:
        print(f"[Font] Gagal memuat font dari folder: {exc}")

    if sys.platform.startswith("win") and not _poppins_tersedia():
        try:
            _pasang_font_windows(ada_berkas)
        except Exception as exc:
            print(f"[Font] Gagal memasang font: {exc}")
    if not _poppins_tersedia():
        print("[Font] Poppins belum terdeteksi. Instal manual: klik dua kali file .ttf lalu Install.")
    else:
        print(f"[Font] Poppins aktif (sumber: {os.path.dirname(ada_berkas[0])})")


_muat_font_poppins()

NAMA_BULAN = (
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
)


def _format_bulan_pendek(ym):
    """Ubah 'YYYY-MM' menjadi label singkat seperti 'Des 26'."""
    try:
        y, m = ym.split("-")
        return f"{NAMA_BULAN[int(m)]} {y[2:]}"
    except (ValueError, IndexError):
        return ym


def _format_bulan_panjang(ym):
    """Ubah 'YYYY-MM' menjadi 'Des 2026'."""
    try:
        y, m = ym.split("-")
        return f"{NAMA_BULAN[int(m)]} {y}"
    except (ValueError, IndexError):
        return ym


def _format_ringkas_rp(nilai):
    """Format nominal ringkas untuk sumbu grafik dan label puncak."""
    neg = nilai < 0
    v = abs(nilai)
    if v >= 1_000_000_000:
        s = f"{v / 1_000_000_000:.1f}".rstrip("0").rstrip(".").replace(".", ",") + " M"
    elif v >= 1_000_000:
        s = f"{v / 1_000_000:.1f}".rstrip("0").rstrip(".").replace(".", ",") + " jt"
    elif v >= 1_000:
        s = f"{round(v / 1_000)} rb"
    else:
        s = str(int(v))
    return f"-Rp {s}" if neg else f"Rp {s}"


def _titik_sudut_bulat(x1, y1, x2, y2, radius, langkah=8):
    """Hasilkan koordinat poligon persegi panjang dengan sudut membulat halus."""
    w = max(0, x2 - x1)
    h = max(0, y2 - y1)
    r = max(0, min(radius, w / 2, h / 2))
    if r <= 0:
        return [x1, y1, x2, y1, x2, y2, x1, y2]
    titik = []
    sudut_pusat = (
        (x2 - r, y1 + r, -90, 0),
        (x2 - r, y2 - r, 0, 90),
        (x1 + r, y2 - r, 90, 180),
        (x1 + r, y1 + r, 180, 270),
    )
    for cx, cy, awal, akhir in sudut_pusat:
        for i in range(langkah + 1):
            rad = math.radians(awal + (akhir - awal) * (i / langkah))
            titik.extend((cx + r * math.cos(rad), cy + r * math.sin(rad)))
    return titik


def _muat_logo(path, ukuran):
    """Muat gambar logo dan perkecil agar pas di header (tinggi maksimal = ukuran)."""
    from PIL import Image, ImageTk

    img = Image.open(path).convert("RGBA")
    img.thumbnail((ukuran * 2, ukuran), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


def _campur_warna(c1, c2, p):
    """Campurkan dua warna heksadesimal dengan proporsi p (0 sampai 1)."""
    a = [int(c1[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i : i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(
        round(x + (y - x) * p) for x, y in zip(a, b)
    )


def _warna_gradien(y, tinggi):
    proporsi = min(max(y / max(tinggi, 1), 0), 1)
    return _campur_warna(GRADIEN_ATAS, GRADIEN_BAWAH, proporsi)


class LatarGradien(tk.Canvas):
    """Canvas background yang menggambar gradasi vertikal."""

    def __init__(self, parent):
        super().__init__(parent, highlightthickness=0, bd=0)
        self.bind("<Configure>", self._gambar)

    def _gambar(self, _event=None):
        self.delete("all")
        lebar = max(self.winfo_width(), 1)
        tinggi = max(self.winfo_height(), 1)
        for y in range(0, tinggi, 2):
            self.create_rectangle(
                0, y, lebar, min(y + 2, tinggi),
                fill=_warna_gradien(y, tinggi), outline="",
            )


class KartuBulat(tk.Canvas):
    """Panel atau kartu bersudut membulat berbasis Canvas tanpa dependensi eksternal."""

    def __init__(
        self,
        parent,
        fill=SURFACE,
        border=BORDER,
        radius=16,
        border_width=1,
        padx=0,
        pady=0,
        fit_height=False,
        fit_width=False,
        bg_outer=None,
    ):
        outer = bg_outer or parent.cget("bg")
        super().__init__(
            parent, bg=outer, highlightthickness=0, bd=0, width=1, height=1
        )
        self._fill = fill
        self._border = border
        self._base_border = border
        self._radius = radius
        self._border_width = border_width
        self._base_bw = border_width
        self._padx = padx
        self._pady = pady
        self._fit_height = fit_height
        self._fit_width = fit_width
        self._last_req_h = 0
        self._last_req_w = 0
        self._shape_id = self.create_polygon(
            0, 0, 0, 0, fill=fill, outline=border, width=border_width
        )
        self.inner = tk.Frame(self, bg=fill)
        self._win_id = self.create_window(padx, pady, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._on_canvas_configure)
        self.bind("<Map>", self._on_inner_configure)
        self.inner.bind("<Configure>", self._on_inner_configure)

    def _on_canvas_configure(self, event):
        w = max(4, event.width)
        h = max(4, event.height)
        bw = self._border_width
        inset = bw / 2 + 0.5
        pts = _titik_sudut_bulat(inset, inset, w - inset, h - inset, self._radius)
        self.coords(self._shape_id, *pts)
        inner_w = max(1, w - 2 * self._padx)
        inner_h = max(1, h - 2 * self._pady)
        self.coords(self._win_id, self._padx, self._pady)
        if not self._fit_width:
            self.itemconfigure(self._win_id, width=inner_w)
        if not self._fit_height:
            self.itemconfigure(self._win_id, height=inner_h)

    def _on_inner_configure(self, _event=None):
        cfg = {}
        if self._fit_height:
            req_h = self.inner.winfo_reqheight() + 2 * self._pady
            if req_h > 4 and self._last_req_h != req_h:
                self._last_req_h = req_h
                cfg["height"] = req_h
        if self._fit_width:
            req_w = self.inner.winfo_reqwidth() + 2 * self._padx
            if req_w > 4 and self._last_req_w != req_w:
                self._last_req_w = req_w
                cfg["width"] = req_w
        if cfg:
            self.configure(**cfg)

    def set_border(self, border, width=None):
        self._border = border
        if width is not None:
            self._border_width = width
        self.itemconfigure(
            self._shape_id, outline=self._border, width=self._border_width
        )
        w = self.winfo_width()
        h = self.winfo_height()
        if w > 4 and h > 4:
            inset = self._border_width / 2 + 0.5
            pts = _titik_sudut_bulat(inset, inset, w - inset, h - inset, self._radius)
            self.coords(self._shape_id, *pts)

    def set_fill(self, fill, border=None):
        self._fill = fill
        outline = border or fill
        self._border = outline
        self.itemconfigure(self._shape_id, fill=fill, outline=outline)
        self.inner.configure(bg=fill)


class TombolBulat(tk.Canvas):
    """Tombol bersudut membulat dengan animasi hover dan kilau klik."""

    def __init__(
        self,
        parent,
        text,
        command=None,
        bg=PRIMARY,
        fg="#FFFFFF",
        border=None,
        radius=10,
        padx=14,
        pady=9,
        font=(FONT, 8, "bold"),
        expand=False,
    ):
        outer = parent.cget("bg")
        self._font = font
        self._padx = padx
        self._pady = pady
        self._radius = radius
        self._base_color = bg
        self._current_bg = bg
        self._fg = fg
        self._border = border or bg
        self._command = command
        self._animasi_job = None
        self._klik_job = None

        probe = tk.Label(parent, text=text, font=font)
        req_w = probe.winfo_reqwidth() + padx * 2
        req_h = probe.winfo_reqheight() + pady * 2
        probe.destroy()

        super().__init__(
            parent,
            width=1 if expand else req_w,
            height=req_h,
            bg=outer,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._hover_color = self._campur(bg, SURFACE, 0.18) if bg != SURFACE else PALE
        self._shape_id = self.create_polygon(
            0, 0, 0, 0, fill=bg, outline=self._border, width=1
        )
        self._text_id = self.create_text(
            req_w / 2, req_h / 2, text=text, fill=fg, font=font
        )

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", lambda _e: self._animasi_warna(self._hover_color))
        self.bind("<Leave>", lambda _e: self._animasi_warna(self._base_color))
        self.bind("<Button-1>", self._on_click)

    @staticmethod
    def _campur(c1, c2, p):
        a = tuple(int(c1[i : i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(c2[i : i + 2], 16) for i in (1, 3, 5))
        return "#%02x%02x%02x" % tuple(round(x + (y - x) * p) for x, y in zip(a, b))

    def _redraw(self, event=None):
        w = event.width if event else self.winfo_width()
        h = event.height if event else self.winfo_height()
        if w < 4 or h < 4:
            return
        pts = _titik_sudut_bulat(0.5, 0.5, w - 0.5, h - 0.5, self._radius)
        self.coords(self._shape_id, *pts)
        self.coords(self._text_id, w / 2, h / 2)

    def _set_bg(self, color):
        self._current_bg = color
        outline = self._border if self._border != self._base_color else color
        self.itemconfigure(self._shape_id, fill=color, outline=outline)

    def _batalkan_animasi(self):
        for attr in ("_animasi_job", "_klik_job"):
            job = getattr(self, attr, None)
            if job:
                try:
                    self.after_cancel(job)
                except tk.TclError:
                    pass
                setattr(self, attr, None)

    def set_colors(self, bg, fg, border=None):
        self._batalkan_animasi()
        self._base_color = bg
        self._fg = fg
        self._border = border or bg
        self._hover_color = self._campur(bg, SURFACE, 0.18) if bg != SURFACE else PALE
        if bg == PALE:
            self._hover_color = "#DCE8F2"
        self._set_bg(bg)
        self.itemconfigure(self._text_id, fill=fg)

    def _animasi_warna(self, target):
        self._batalkan_animasi()
        start = self._current_bg
        a = tuple(int(start[i : i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(target[i : i + 2], 16) for i in (1, 3, 5))
        step = [0]

        def frame():
            if not self.winfo_exists():
                return
            step[0] += 1
            p = min(step[0] / 7, 1)
            color = "#%02x%02x%02x" % tuple(
                round(x + (y - x) * p) for x, y in zip(a, b)
            )
            self._set_bg(color)
            if step[0] < 7:
                self._animasi_job = self.after(16, frame)
            else:
                self._animasi_job = None

        frame()

    def _on_click(self, _event=None):
        if self._command:
            self._command()
        if self.winfo_exists():
            self._animasi_klik()

    def _animasi_klik(self):
        if not self.winfo_exists():
            return
        self._batalkan_animasi()
        highlight = self._campur(self._base_color, "#FFFFFF", 0.35)
        self._set_bg(highlight)

        def selesai():
            self._klik_job = None
            if self.winfo_exists():
                self._set_bg(self._base_color)

        self._klik_job = self.after(70, selesai)


class DropdownBulat(tk.Frame):
    """Dropdown custom dengan sudut membulat dan efek hover yang halus."""

    def __init__(self, parent, variable, values, command=None, width=132, height=32):
        super().__init__(parent, bg=parent.cget("bg"), width=width, height=height)
        self.variable = variable
        self.values = tuple(values)
        self.command = command
        self._width = width
        self._height = height
        self._base_fill = PALE
        self._hover_fill = "#DCE9F5"
        self._fill = self._base_fill
        self._menu = None
        self._canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg=parent.cget("bg"),
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._canvas.pack(fill="both", expand=True)
        self._canvas.bind("<Configure>", self._gambar)
        self._canvas.bind("<Enter>", lambda _e: self._ubah_fill(self._hover_fill))
        self._canvas.bind("<Leave>", lambda _e: self._ubah_fill(self._base_fill))
        self._canvas.bind("<Button-1>", self._buka_menu)
        self.variable.trace_add("write", lambda *_args: self._gambar())
        self._gambar()

    def _gambar(self, _event=None):
        c = self._canvas
        c.delete("all")
        w = max(self._width, c.winfo_width())
        h = max(self._height, c.winfo_height())
        c.create_polygon(
            _titik_sudut_bulat(1, 1, w - 1, h - 1, 10),
            fill=self._fill,
            outline=BORDER,
            width=1,
        )
        c.create_text(
            12, h / 2,
            text=self.variable.get(),
            fill=PRIMARY,
            font=(FONT, 8, "bold"),
            anchor="w",
        )
        c.create_text(
            w - 13, h / 2 - 1,
            text="▾",
            fill=PRIMARY,
            font=(FONT, 11, "bold"),
            anchor="center",
        )

    def _ubah_fill(self, warna):
        self._fill = warna
        self._gambar()

    def _buka_menu(self, _event=None):
        if self._menu is not None:
            try:
                self._menu.destroy()
            except tk.TclError:
                pass
        menu = tk.Menu(
            self,
            tearoff=0,
            bg=SURFACE,
            fg=INK,
            activebackground=PALE,
            activeforeground=PRIMARY,
            relief="solid",
            bd=1,
            borderwidth=1,
            font=(FONT, 8),
        )
        self._menu = menu
        for nilai in self.values:
            menu.add_command(
                label=nilai,
                command=lambda v=nilai: self._pilih(v),
            )
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 4
        menu.tk_popup(x, y)
        menu.grab_release()

    def _pilih(self, nilai):
        self.variable.set(nilai)
        if self.command:
            self.command(nilai)


class KalenderDatePicker:
    """Popup kalender ringan berbasis Tkinter untuk memilih tanggal transaksi."""

    NAMA_HARI = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")
    NAMA_BULAN = (
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember",
    )

    def __init__(self, parent, variable, owner=None, on_select=None):
        self.parent = parent
        self.owner = owner or parent
        self.variable = variable
        self.on_select = on_select
        try:
            awal = datetime.strptime(variable.get().strip(), "%Y-%m-%d")
        except (ValueError, TypeError):
            awal = datetime.today()
        self.tahun = awal.year
        self.bulan = awal.month
        self.terpilih = awal.date()

        self.win = tk.Toplevel(parent)
        self.win.title("Pilih tanggal")
        self.win.configure(bg=SURFACE)
        self.win.resizable(False, False)
        self.win.transient(parent.winfo_toplevel())
        self.win.protocol("WM_DELETE_WINDOW", self.tutup)
        self.win.bind("<Escape>", lambda _e: self.tutup())
        self._bangun()
        self._posisikan()
        self._gambar()
        self.win.grab_set()
        self.win.focus_set()

    def _posisikan(self):
        self.win.update_idletasks()
        x = self.parent.winfo_rootx()
        y = self.parent.winfo_rooty() + self.parent.winfo_height() + 4
        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        w = self.win.winfo_reqwidth()
        h = self.win.winfo_reqheight()
        x = max(0, min(x, sw - w - 8))
        y = max(0, min(y, sh - h - 8))
        self.win.geometry(f"+{x}+{y}")

    def _bangun(self):
        self.header = tk.Frame(self.win, bg=PRIMARY)
        self.header.pack(fill="x", padx=8, pady=(8, 4))
        tk.Button(
            self.header, text="‹", command=lambda: self._ubah_bulan(-1),
            bg=PRIMARY, fg="white", activebackground=TEAL, activeforeground="white",
            relief="flat", bd=0, font=(FONT, 14, "bold"), width=2,
        ).pack(side="left")
        self.label_bulan = tk.Label(
            self.header, bg=PRIMARY, fg="white", font=(FONT, 9, "bold"), width=18
        )
        self.label_bulan.pack(side="left", expand=True)
        tk.Button(
            self.header, text="›", command=lambda: self._ubah_bulan(1),
            bg=PRIMARY, fg="white", activebackground=TEAL, activeforeground="white",
            relief="flat", bd=0, font=(FONT, 14, "bold"), width=2,
        ).pack(side="right")

        self.grid_hari = tk.Frame(self.win, bg=SURFACE)
        self.grid_hari.pack(padx=10, pady=(0, 5))
        for idx, nama in enumerate(self.NAMA_HARI):
            tk.Label(
                self.grid_hari, text=nama, bg=SURFACE, fg=MUTED,
                font=(FONT, 8, "bold"), width=4,
            ).grid(row=0, column=idx, pady=(0, 3))

        tk.Button(
            self.win, text="Hari ini", command=self._pilih_hari_ini,
            bg=PALE, fg=PRIMARY, activebackground=ROW_HOVER, relief="flat",
            bd=0, font=(FONT, 8, "bold"), padx=8, pady=4,
        ).pack(fill="x", padx=10, pady=(0, 9))

    def _gambar(self):
        for child in self.grid_hari.winfo_children():
            if int(child.grid_info().get("row", 0)) > 0:
                child.destroy()
        self.label_bulan.configure(text=f"{self.NAMA_BULAN[self.bulan - 1]} {self.tahun}")
        for minggu, pekan in enumerate(calendar.monthcalendar(self.tahun, self.bulan), 1):
            for kolom, hari in enumerate(pekan):
                if not hari:
                    continue
                tanggal = date(self.tahun, self.bulan, hari)
                aktif = tanggal == self.terpilih
                tk.Button(
                    self.grid_hari, text=str(hari), width=4,
                    command=lambda t=tanggal: self._pilih(t),
                    bg=PRIMARY if aktif else SURFACE,
                    fg="white" if aktif else INK,
                    activebackground=TEAL if aktif else PALE,
                    activeforeground="white" if aktif else INK,
                    relief="flat", bd=0, font=(FONT, 8, "bold" if aktif else "normal"),
                    padx=1, pady=4,
                ).grid(row=minggu, column=kolom, padx=1, pady=1)

    def _ubah_bulan(self, arah):
        self.bulan += arah
        if self.bulan < 1:
            self.bulan, self.tahun = 12, self.tahun - 1
        elif self.bulan > 12:
            self.bulan, self.tahun = 1, self.tahun + 1
        self._gambar()

    def _pilih_hari_ini(self):
        self._pilih(date.today())

    def _pilih(self, tanggal):
        self.variable.set(tanggal.strftime("%Y-%m-%d"))
        if self.on_select:
            self.on_select()
        self.tutup()

    def tutup(self):
        try:
            self.win.grab_release()
        except tk.TclError:
            pass
        if getattr(self.owner, "_date_picker", None) is self:
            self.owner._date_picker = None
        self.win.destroy()


class TabelCanvas(tk.Frame):
    """Tabel bergaris kisi rapi berbasis Canvas: cepat, sejajar sempurna, tanpa teks terpotong.

    Mendukung gulir atas-bawah dan kanan-kiri. Kolom 'catatan' otomatis melebar
    jika ada catatan lebih dari 15 karakter.
    """

    BATAS_CATATAN = 15

    def __init__(
        self,
        parent,
        columns,
        row_height=38,
        header_height=40,
        empty_text="Belum ada transaksi untuk ditampilkan.",
    ):
        super().__init__(parent, bg=SURFACE)
        # columns: [(key, title, base_width, weight, anchor), ...]
        self._columns = columns
        self._catatan_idx = next(
            (i for i, column in enumerate(columns) if column[0] == "catatan"), None
        )
        self._row_height = row_height
        self._header_height = header_height
        self._empty_text = empty_text
        self._rows = []
        self._preferred_content_w = 0
        self._selected = set()
        self._hover_idx = None
        self._last_clicked = None
        self._highlight_idx = None
        self._double_click_cb = None
        self._col_widths = [c[2] for c in columns]
        # Lebar dasar kolom (kolom catatan bisa melebar mengikuti isi)
        self._base = [c[2] for c in columns]

        self._font_header = tkfont.Font(family=FONT, size=8, weight="bold")
        self._font_body = tkfont.Font(family=FONT, size=9)
        self._font_bold = tkfont.Font(family=FONT, size=9, weight="bold")

        header_row = tk.Frame(self, bg=PALE)
        header_row.pack(fill="x", side="top")
        self._header_canvas = tk.Canvas(
            header_row,
            height=header_height,
            bg=PALE,
            highlightthickness=0,
            bd=0,
            xscrollincrement=20,
        )
        self._header_canvas.pack(side="left", fill="x", expand=True)
        self._sb_corner = tk.Canvas(
            header_row,
            width=16,
            height=header_height,
            bg=PALE,
            highlightthickness=0,
            bd=0,
        )
        self._sb_corner.pack(side="right", fill="y")

        # Scrollbar horizontal dipasang LEBIH DULU di bawah agar tidak terdesak hilang.
        self._hscroll = ttk.Scrollbar(
            self, orient="horizontal", command=self._on_horizontal_scrollbar
        )
        self._hscroll.pack(side="bottom", fill="x", pady=(3, 0))

        body_row = tk.Frame(self, bg=SURFACE)
        body_row.pack(fill="both", expand=True)
        self._body_canvas = tk.Canvas(
            body_row,
            bg=SURFACE,
            highlightthickness=0,
            bd=0,
            yscrollincrement=row_height,
            xscrollincrement=20,
        )
        self._scroll = ttk.Scrollbar(
            body_row, orient="vertical", command=self._on_scrollbar
        )
        self._body_canvas.configure(
            yscrollcommand=self._scroll.set,
            xscrollcommand=self._hscroll.set,
        )
        self._body_canvas.pack(side="left", fill="both", expand=True)
        self._scroll.pack(side="right", fill="y")

        self._body_canvas.bind("<Configure>", self._on_resize)
        self._body_canvas.bind("<Button-1>", self._on_click)
        self._body_canvas.bind("<Double-1>", self._on_double_click)
        self._body_canvas.bind("<Motion>", self._on_motion)
        self._body_canvas.bind("<Leave>", self._on_leave)
        for widget in (self._body_canvas, self._header_canvas):
            widget.bind("<MouseWheel>", self._on_mousewheel)
            widget.bind("<Shift-MouseWheel>", self._on_shift_mousewheel)
            widget.bind("<Button-4>", self._on_mousewheel)  # Linux
            widget.bind("<Button-5>", self._on_mousewheel)  # Linux
            widget.bind("<Shift-Button-4>", self._on_shift_mousewheel)
            widget.bind("<Shift-Button-5>", self._on_shift_mousewheel)

    def _on_scrollbar(self, *args):
        self._body_canvas.yview(*args)
        self._draw_body()

    def _on_horizontal_scrollbar(self, *args):
        self._header_canvas.xview(*args)
        self._body_canvas.xview(*args)
        self._draw_header()
        self._draw_body()

    def _compute_widths(self, total_w):
        base = self._base
        fixed_sum = sum(base[i] for i, c in enumerate(self._columns) if c[3] == 0)
        flex_cols = [
            (i, base[i], c[3]) for i, c in enumerate(self._columns) if c[3] > 0
        ]
        flex_min_sum = sum(c[1] for c in flex_cols)
        extra = total_w - fixed_sum - flex_min_sum
        weight_sum = sum(c[2] for c in flex_cols) or 1

        widths = list(base)
        if extra >= 0:
            used_extra = 0
            for pos, (idx, base_w, weight) in enumerate(flex_cols):
                add = (
                    (extra - used_extra)
                    if pos == len(flex_cols) - 1
                    else round(extra * weight / weight_sum)
                )
                used_extra += add
                widths[idx] = base_w + add
        else:
            avail_flex = max(len(flex_cols) * 50, total_w - fixed_sum)
            used = 0
            for pos, (idx, _base_w, weight) in enumerate(flex_cols):
                w_col = (
                    (avail_flex - used)
                    if pos == len(flex_cols) - 1
                    else round(avail_flex * weight / weight_sum)
                )
                used += w_col
                widths[idx] = max(48, w_col)
        return widths

    def _on_resize(self, _event=None):
        w = self._body_canvas.winfo_width()
        if w < 10:
            w = self._header_canvas.winfo_width()
        if w < 10:
            return
        sb_w = self._scroll.winfo_width()
        if sb_w > 4 and int(self._sb_corner.cget("width")) != sb_w:
            self._sb_corner.configure(width=sb_w)
        min_content_w = max(sum(self._base), self._preferred_content_w)
        self._col_widths = self._compute_widths(max(w, min_content_w))
        self._draw_header()
        self._draw_body()

    def _draw_header(self):
        hc = self._header_canvas
        hc.delete("all")
        w = max(hc.winfo_width(), sum(self._col_widths))
        h = self._header_height
        hc.create_rectangle(0, 0, w, h, fill=PALE, outline="")
        x = 0
        for idx, (_key, title, _base, _weight, anchor) in enumerate(self._columns):
            cw = self._col_widths[idx]
            pad = 12
            if anchor == "center":
                tx, t_anc = x + cw / 2, "center"
            elif anchor == "e":
                tx, t_anc = x + cw - pad, "e"
            else:
                tx, t_anc = x + pad, "w"
            hc.create_text(
                tx,
                h / 2,
                text=title,
                fill=PRIMARY,
                font=self._font_header,
                anchor=t_anc,
            )
            if idx < len(self._columns) - 1:
                hc.create_line(x + cw, 8, x + cw, h - 8, fill=BORDER)
            x += cw
        hc.create_line(0, h - 1, w, h - 1, fill=BORDER)
        hc.configure(scrollregion=(0, 0, w, h))

        sc = self._sb_corner
        sc.delete("all")
        sw = max(sc.winfo_width(), 16)
        sc.create_rectangle(0, 0, sw, h, fill=PALE, outline="")
        sc.create_line(0, h - 1, sw, h - 1, fill=BORDER)

    @staticmethod
    def _potong_teks(text, font_obj, max_w):
        if max_w <= 8 or font_obj.measure(text) <= max_w:
            return text
        if font_obj.measure("…") >= max_w:
            return ""
        lo, hi = 0, len(text)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if font_obj.measure(text[:mid] + "…") <= max_w:
                lo = mid
            else:
                hi = mid - 1
        return text[:lo] + "…"

    def _draw_body(self):
        bc = self._body_canvas
        bc.delete("all")
        w = max(bc.winfo_width(), sum(self._col_widths))
        rh = self._row_height

        if not self._rows:
            view_w = max(bc.winfo_width(), 1)
            ch = max(bc.winfo_height(), 120)
            bc.create_text(
                view_w / 2, ch / 2, text=self._empty_text, fill=MUTED, font=self._font_body
            )
            bc.configure(scrollregion=(0, 0, w, ch))
            return

        total_h = len(self._rows) * rh
        bc.configure(scrollregion=(0, 0, w, total_h))

        top_y = bc.canvasy(0)
        view_h = max(bc.winfo_height(), rh * 10)
        first = max(0, int(top_y // rh) - 1)
        last = min(len(self._rows), int((top_y + view_h) // rh) + 2)

        for r_idx in range(first, last):
            row = self._rows[r_idx]
            y1 = r_idx * rh
            y2 = y1 + rh
            if r_idx == self._highlight_idx:
                bg = PALE
            elif r_idx in self._selected:
                bg = ROW_SEL
            elif r_idx == self._hover_idx:
                bg = ROW_HOVER
            else:
                bg = SURFACE if r_idx % 2 == 0 else ROW_ALT

            bc.create_rectangle(0, y1, w, y2, fill=bg, outline="")
            tag = row["tag"]
            vals = row["values"]
            x = 0
            for c_idx, (_key, _title, _base, _weight, anchor) in enumerate(
                self._columns
            ):
                cw = self._col_widths[c_idx]
                pad = 12
                fg = INK
                font_obj = self._font_body
                if tag == "pemasukan" and c_idx in (3, 5):
                    fg, font_obj = TEAL, self._font_bold
                elif tag == "pengeluaran" and c_idx in (3, 5):
                    fg, font_obj = EXPENSE, self._font_bold
                elif tag == "aman" and c_idx == 4:
                    fg, font_obj = TEAL, self._font_bold
                elif tag == "peringatan" and c_idx == 4:
                    fg, font_obj = CYAN, self._font_bold
                elif tag == "lebih" and c_idx == 4:
                    fg, font_obj = EXPENSE, self._font_bold

                raw = (
                    str(vals[c_idx]).replace("\r", " ").replace("\n", " ")
                    if c_idx < len(vals)
                    else ""
                )
                disp = raw if c_idx == self._catatan_idx else self._potong_teks(
                    raw, font_obj, cw - pad * 2
                )
                if anchor == "center":
                    tx, t_anc = x + cw / 2, "center"
                elif anchor == "e":
                    tx, t_anc = x + cw - pad, "e"
                else:
                    tx, t_anc = x + pad, "w"
                bc.create_text(
                    tx,
                    (y1 + y2) / 2,
                    text=disp,
                    fill=fg,
                    font=font_obj,
                    anchor=t_anc,
                )

                if c_idx < len(self._columns) - 1:
                    bc.create_line(x + cw, y1, x + cw, y2, fill=CELL_BORDER)
                x += cw
            bc.create_line(0, y2 - 1, w, y2 - 1, fill=CELL_BORDER)

    def _row_at_y(self, y):
        cy = self._body_canvas.canvasy(y)
        idx = int(cy // self._row_height)
        return idx if 0 <= idx < len(self._rows) else None

    def _on_click(self, event):
        idx = self._row_at_y(event.y)
        if idx is None:
            self._selected.clear()
            self._draw_body()
            return
        ctrl = bool(event.state & 0x0004)
        shift = bool(event.state & 0x0001)
        if shift and self._last_clicked is not None:
            lo, hi = sorted((self._last_clicked, idx))
            if not ctrl:
                self._selected.clear()
            self._selected.update(range(lo, hi + 1))
        elif ctrl:
            if idx in self._selected:
                self._selected.remove(idx)
            else:
                self._selected.add(idx)
            self._last_clicked = idx
        else:
            self._selected = {idx}
            self._last_clicked = idx
        self._draw_body()

    def _on_double_click(self, event):
        idx = self._row_at_y(event.y)
        if idx is None:
            return
        self._selected = {idx}
        self._last_clicked = idx
        self._draw_body()
        if self._double_click_cb:
            self._double_click_cb()

    def _on_motion(self, event):
        idx = self._row_at_y(event.y)
        if idx != self._hover_idx:
            self._hover_idx = idx
            self._draw_body()

    def _on_leave(self, _event=None):
        if self._hover_idx is not None:
            self._hover_idx = None
            self._draw_body()

    @staticmethod
    def _arah_roda(event):
        if getattr(event, "num", None) == 4:
            return -1
        if getattr(event, "num", None) == 5:
            return 1
        return int(-1 * (event.delta / 120)) or (-1 if event.delta > 0 else 1)

    def _on_mousewheel(self, event):
        if len(self._rows) * self._row_height > self._body_canvas.winfo_height():
            self._body_canvas.yview_scroll(self._arah_roda(event), "units")
            self._draw_body()
        return "break"

    def _on_shift_mousewheel(self, event):
        arah = self._arah_roda(event) * 3
        self._header_canvas.xview_scroll(arah, "units")
        self._body_canvas.xview_scroll(arah, "units")
        self._draw_header()
        self._draw_body()
        return "break"

    def set_rows(self, rows_data):
        self._rows = [{"values": tuple(vals), "tag": tag} for vals, tag in rows_data]
        self._base = [c[2] for c in self._columns]
        if self._catatan_idx is not None:
            f = self._font_body
            # Lebar minimal muat ±15 karakter; jika ada catatan lebih lebar,
            # kolom melebar sehingga tabel bisa digulir ke kanan/kiri.
            catatan_w = max(
                self._base[self._catatan_idx],
                f.measure("0" * self.BATAS_CATATAN) + 24,
            )
            for row in self._rows:
                if self._catatan_idx < len(row["values"]):
                    teks = str(row["values"][self._catatan_idx]).replace("\r", " ").replace("\n", " ")
                    catatan_w = max(catatan_w, f.measure(teks) + 24)
            self._base[self._catatan_idx] = catatan_w
        self._preferred_content_w = sum(self._base)
        self._selected.clear()
        self._hover_idx = None
        self._last_clicked = None
        self._highlight_idx = None
        self._body_canvas.yview_moveto(0)
        self._body_canvas.xview_moveto(0)
        self._header_canvas.xview_moveto(0)
        self._on_resize()

    def bind_double_click(self, callback):
        self._double_click_cb = callback

    def selected_values(self):
        return [
            self._rows[i]["values"]
            for i in sorted(self._selected)
            if 0 <= i < len(self._rows)
        ]

    def row_count(self):
        return len(self._rows)

    def highlight_first(self):
        if self._rows:
            self._highlight_idx = 0
            self._draw_body()

    def restore_first(self):
        if not self.winfo_exists():
            return
        if self._highlight_idx is not None:
            self._highlight_idx = None
            self._draw_body()


class GrafikAnalisis(tk.Frame):
    """Panel analisis tren bulanan dengan grafik naik-turun interaktif dan ringkasan kategori."""

    def __init__(self, parent):
        super().__init__(parent, bg=SURFACE)
        self._data_transaksi = []
        self._mode = "semua"  # 'semua' | 'pengeluaran' | 'pemasukan'
        self._rentang = 12  # 6 | 12 | 0 (0 = semua)
        self._seri_bulanan = []  # list of {"ym": str, "masuk": int, "keluar": int}
        self._hover_idx = None
        self._titik_koordinat = []  # [(x, y_masuk, y_keluar), ...]

        self._font_axis = tkfont.Font(family=FONT, size=8)
        self._font_bold = tkfont.Font(family=FONT, size=8, weight="bold")
        self._font_tip = tkfont.Font(family=FONT, size=8)
        self._font_tip_b = tkfont.Font(family=FONT, size=8, weight="bold")

        self._bangun_ui()

    def _bangun_ui(self):
        # Baris kontrol filter grafik
        ctrl = tk.Frame(self, bg=SURFACE)
        ctrl.pack(fill="x", pady=(0, 8))

        kiri = tk.Frame(ctrl, bg=SURFACE)
        kiri.pack(side="left", fill="x", expand=True)
        tk.Label(
            kiri,
            text="Grafik Tren Bulanan",
            bg=SURFACE,
            fg=INK,
            font=(FONT, 11, "bold"),
        ).pack(anchor="w")
        tk.Label(
            kiri,
            text="Arahkan kursor ke titik bulan untuk melihat rincian pemasukan & pengeluaran.",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8),
        ).pack(anchor="w")

        kanan = tk.Frame(ctrl, bg=SURFACE)
        kanan.pack(side="right", anchor="n")

        # Dropdown jenis seri grafik.
        mode_frame = tk.Frame(kanan, bg=SURFACE)
        mode_frame.pack(side="left", padx=(0, 8))
        tk.Label(
            mode_frame,
            text="Kategori",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8, "bold"),
        ).pack(side="left", padx=(0, 6))

        self._opsi_mode = {
            "Semua": "semua",
            "Keluar": "pengeluaran",
            "Masuk": "pemasukan",
        }
        self._var_mode = tk.StringVar(value="Semua")
        self._mode_dropdown = DropdownBulat(
            mode_frame,
            variable=self._var_mode,
            values=tuple(self._opsi_mode.keys()),
            command=lambda _nilai: self._on_mode_dropdown(),
            width=118,
            height=32,
        )
        self._mode_dropdown.pack(side="left")

        # Dropdown rentang bulan agar pilihan periode lebih ringkas dan mudah ditambah.
        rentang_frame = tk.Frame(kanan, bg=SURFACE)
        rentang_frame.pack(side="left", padx=(0, 0))
        tk.Label(
            rentang_frame,
            text="Rentang",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8, "bold"),
        ).pack(side="left", padx=(0, 6))

        self._opsi_rentang = {
            "3 bulan": 3,
            "6 bulan": 6,
            "12 bulan": 12,
            "24 bulan": 24,
            "Semua data": 0,
        }
        self._var_rentang = tk.StringVar(value="12 bulan")
        self._rentang_dropdown = DropdownBulat(
            rentang_frame,
            variable=self._var_rentang,
            values=tuple(self._opsi_rentang.keys()),
            command=lambda _nilai: self._on_rentang_dropdown(),
            width=132,
            height=32,
        )
        self._rentang_dropdown.pack(side="left")

        # 3 kartu sorotan ringkas
        stat_row = tk.Frame(self, bg=SURFACE)
        stat_row.pack(fill="x", pady=(0, 8))
        for c in range(3):
            stat_row.columnconfigure(c, weight=1, uniform="astat")

        self.var_puncak_keluar = tk.StringVar(value="-")
        self.var_puncak_keluar_val = tk.StringVar(value="Rp 0")
        self.var_puncak_masuk = tk.StringVar(value="-")
        self.var_puncak_masuk_val = tk.StringVar(value="Rp 0")
        self.var_rata_keluar = tk.StringVar(value="Rp 0")
        self.var_rata_info = tk.StringVar(value="0 bulan aktif")

        kartu_info = (
            (
                "PENGELUARAN TERTINGGI",
                self.var_puncak_keluar_val,
                self.var_puncak_keluar,
                EXPENSE,
                RED_SOFT,
                "#F4D6D0",
            ),
            (
                "PEMASUKAN TERTINGGI",
                self.var_puncak_masuk_val,
                self.var_puncak_masuk,
                TEAL,
                GREEN_SOFT,
                "#CBE4EE",
            ),
            (
                "RATA-RATA PENGELUARAN",
                self.var_rata_keluar,
                self.var_rata_info,
                PRIMARY,
                PALE,
                BORDER,
            ),
        )
        for idx, (judul, var_val, var_sub, fg, bg_pill, brd) in enumerate(kartu_info):
            box = KartuBulat(
                stat_row,
                fill=bg_pill,
                border=brd,
                radius=10,
                border_width=1,
                padx=11,
                pady=6,
                fit_height=True,
                bg_outer=SURFACE,
            )
            box.grid(row=0, column=idx, sticky="nsew", padx=(0, 10 if idx < 2 else 0))
            tk.Label(
                box.inner, text=judul, bg=bg_pill, fg=MUTED, font=(FONT, 7, "bold")
            ).pack(anchor="w")
            tk.Label(
                box.inner,
                textvariable=var_val,
                bg=bg_pill,
                fg=fg,
                font=(FONT, 11, "bold"),
            ).pack(anchor="w", pady=(1, 0))
            tk.Label(
                box.inner, textvariable=var_sub, bg=bg_pill, fg=INK, font=(FONT, 7)
            ).pack(anchor="w")

        # Area grafik utama
        chart_wrap = KartuBulat(
            self,
            fill=SURFACE,
            border=BORDER,
            radius=12,
            border_width=1,
            padx=8,
            pady=6,
            bg_outer=SURFACE,
        )
        chart_wrap.pack(fill="both", expand=True)
        self._canvas = tk.Canvas(
            chart_wrap.inner, bg=SURFACE, highlightthickness=0, bd=0, width=1, height=1
        )
        self._canvas.pack(fill="both", expand=True)
        self._canvas.bind("<Configure>", lambda _e: self._gambar_grafik())
        self._canvas.bind("<Motion>", self._on_motion)
        self._canvas.bind("<Leave>", self._on_leave)

        # Strip Top Kategori Pengeluaran
        self._cat_wrap = KartuBulat(
            self,
            fill=ROW_ALT,
            border=BORDER,
            radius=10,
            border_width=1,
            padx=11,
            pady=6,
            fit_height=True,
            bg_outer=SURFACE,
        )
        self._cat_wrap.pack(fill="x", pady=(8, 0))
        self._cat_frame = self._cat_wrap.inner

    def _on_mode_dropdown(self, _event=None):
        label = self._var_mode.get()
        self._set_mode(self._opsi_mode.get(label, "semua"))

    def _set_mode(self, mode):
        self._mode = mode
        self._gambar_grafik()

    def _on_rentang_dropdown(self, _event=None):
        label = self._var_rentang.get()
        self._set_rentang(self._opsi_rentang.get(label, 12))

    def _set_rentang(self, val):
        self._rentang = val
        self._hover_idx = None
        self._hitung_seri()
        self._perbarui_kategori()
        self._gambar_grafik()

    def perbarui(self, semua_data):
        self._data_transaksi = semua_data
        self._hover_idx = None
        self._hitung_seri()
        self._perbarui_kategori()
        self._gambar_grafik()

    @staticmethod
    def _daftar_bulan_berurutan(ym_awal, ym_akhir):
        y1, m1 = map(int, ym_awal.split("-"))
        y2, m2 = map(int, ym_akhir.split("-"))
        hasil = []
        while (y1, m1) <= (y2, m2):
            hasil.append(f"{y1:04d}-{m1:02d}")
            m1 += 1
            if m1 > 12:
                m1 = 1
                y1 += 1
        return hasil

    def _hitung_seri(self):
        agregat = {}
        for _id, tanggal, jenis, _kat, jumlah, _cat in self._data_transaksi:
            ym = str(tanggal)[:7]
            if len(ym) != 7 or ym[4] != "-":
                continue
            try:
                datetime.strptime(ym, "%Y-%m")
            except ValueError:
                continue
            bucket = agregat.setdefault(ym, {"masuk": 0, "keluar": 0})
            if jenis == "pemasukan":
                bucket["masuk"] += jumlah
            else:
                bucket["keluar"] += jumlah

        if not agregat:
            self._seri_bulanan = []
            self.var_puncak_keluar.set("Belum ada data")
            self.var_puncak_keluar_val.set("Rp 0")
            self.var_puncak_masuk.set("Belum ada data")
            self.var_puncak_masuk_val.set("Rp 0")
            self.var_rata_keluar.set("Rp 0")
            self.var_rata_info.set("0 bulan tercatat")
            return

        semua_ym = sorted(agregat.keys())
        # Isi bulan kosong di antara awal dan akhir agar tren naik-turun terlihat utuh (bila rentang wajar <= 24 bulan).
        y1, m1 = map(int, semua_ym[0].split("-"))
        y2, m2 = map(int, semua_ym[-1].split("-"))
        selisih_bulan = (y2 - y1) * 12 + (m2 - m1) + 1
        if selisih_bulan <= 24:
            bulan_urut = self._daftar_bulan_berurutan(semua_ym[0], semua_ym[-1])
        else:
            bulan_urut = semua_ym

        if self._rentang > 0 and len(bulan_urut) > self._rentang:
            bulan_urut = bulan_urut[-self._rentang :]

        self._seri_bulanan = [
            {
                "ym": ym,
                "masuk": agregat.get(ym, {}).get("masuk", 0),
                "keluar": agregat.get(ym, {}).get("keluar", 0),
            }
            for ym in bulan_urut
        ]

        puncak_keluar = max(self._seri_bulanan, key=lambda x: x["keluar"])
        puncak_masuk = max(self._seri_bulanan, key=lambda x: x["masuk"])
        total_keluar = sum(x["keluar"] for x in self._seri_bulanan)
        rata_keluar = round(total_keluar / len(self._seri_bulanan))

        self.var_puncak_keluar_val.set(rupiah(puncak_keluar["keluar"]))
        self.var_puncak_keluar.set(
            f"Bulan {_format_bulan_panjang(puncak_keluar['ym'])}"
            if puncak_keluar["keluar"] > 0
            else "Belum ada pengeluaran"
        )
        self.var_puncak_masuk_val.set(rupiah(puncak_masuk["masuk"]))
        self.var_puncak_masuk.set(
            f"Bulan {_format_bulan_panjang(puncak_masuk['ym'])}"
            if puncak_masuk["masuk"] > 0
            else "Belum ada pemasukan"
        )
        self.var_rata_keluar.set(rupiah(rata_keluar))
        ket_rentang = (
            f"Dari {len(self._seri_bulanan)} bulan tercatat"
            if self._rentang == 0
            else f"Dari {len(self._seri_bulanan)} bulan terakhir"
        )
        self.var_rata_info.set(ket_rentang)

    def _perbarui_kategori(self):
        for w in self._cat_frame.winfo_children():
            w.destroy()

        bulan_aktif = {x["ym"] for x in self._seri_bulanan}
        per_kat = {}
        total_keluar = 0
        for _id, tanggal, jenis, kat, jumlah, _cat in self._data_transaksi:
            if jenis != "pengeluaran":
                continue
            if bulan_aktif and str(tanggal)[:7] not in bulan_aktif:
                continue
            k = str(kat).strip() or "lainnya"
            per_kat[k] = per_kat.get(k, 0) + jumlah
            total_keluar += jumlah

        tk.Label(
            self._cat_frame,
            text="Pengeluaran Terbesar per Kategori",
            bg=ROW_ALT,
            fg=INK,
            font=(FONT, 8, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        if not per_kat or total_keluar == 0:
            tk.Label(
                self._cat_frame,
                text="Belum ada pengeluaran pada rentang bulan ini.",
                bg=ROW_ALT,
                fg=MUTED,
                font=(FONT, 8),
            ).pack(anchor="w")
            return

        top_kat = sorted(per_kat.items(), key=lambda x: x[1], reverse=True)[:4]
        grid = tk.Frame(self._cat_frame, bg=ROW_ALT)
        grid.pack(fill="x")
        palet = (EXPENSE, PRIMARY, TEAL, CYAN)
        for idx, (kat, nil) in enumerate(top_kat):
            grid.columnconfigure(idx, weight=1, uniform="katcol")
            cell = tk.Frame(grid, bg=ROW_ALT)
            cell.grid(
                row=0,
                column=idx,
                sticky="ew",
                padx=(0, 12 if idx < len(top_kat) - 1 else 0),
            )
            persen = round(nil * 100 / total_keluar)
            atas = tk.Frame(cell, bg=ROW_ALT)
            atas.pack(fill="x")
            tk.Label(
                atas, text=kat.capitalize(), bg=ROW_ALT, fg=INK, font=(FONT, 8, "bold")
            ).pack(side="left")
            tk.Label(
                atas, text=f"{persen}%", bg=ROW_ALT, fg=MUTED, font=(FONT, 8)
            ).pack(side="right")

            bar = tk.Canvas(cell, width=1, height=6, bg=BORDER, highlightthickness=0, bd=0)
            bar.pack(fill="x", pady=(3, 2))
            bar.bind(
                "<Configure>",
                lambda e, c=bar, p=persen, col=palet[idx % 4]: (
                    c.delete("all"),
                    c.create_rectangle(
                        0, 0, max(4, round(e.width * p / 100)), 6, fill=col, outline=""
                    ),
                ),
            )
            tk.Label(
                cell, text=_format_ringkas_rp(nil), bg=ROW_ALT, fg=MUTED, font=(FONT, 7)
            ).pack(anchor="w")

    def _gambar_grafik(self):
        c = self._canvas
        c.delete("all")
        self._titik_koordinat = []

        w = c.winfo_width()
        h = c.winfo_height()
        if w < 40 or h < 40:
            return

        if not self._seri_bulanan:
            c.create_text(
                w / 2,
                h / 2,
                text="Belum ada transaksi untuk dianalisis.\nTambahkan transaksi agar grafik bulanan muncul.",
                fill=MUTED,
                font=(FONT, 9),
                justify="center",
            )
            return

        # Legenda di pojok kanan atas area grafik
        leg_x = w - 16
        if self._mode in ("semua", "pengeluaran"):
            c.create_text(
                leg_x,
                14,
                text="Pengeluaran",
                fill=INK,
                font=self._font_axis,
                anchor="e",
            )
            tw = self._font_axis.measure("Pengeluaran")
            c.create_oval(
                leg_x - tw - 16, 10, leg_x - tw - 8, 18, fill=EXPENSE, outline=""
            )
            leg_x -= tw + 30
        if self._mode in ("semua", "pemasukan"):
            c.create_text(
                leg_x, 14, text="Pemasukan", fill=INK, font=self._font_axis, anchor="e"
            )
            tw = self._font_axis.measure("Pemasukan")
            c.create_oval(
                leg_x - tw - 16, 10, leg_x - tw - 8, 18, fill=TEAL, outline=""
            )

        pad_l, pad_r, pad_t, pad_b = 68, 26, 28, 28
        plot_w = max(40, w - pad_l - pad_r)
        plot_h = max(40, h - pad_t - pad_b)

        nilai_maks = 0
        for d in self._seri_bulanan:
            if self._mode in ("semua", "pemasukan"):
                nilai_maks = max(nilai_maks, d["masuk"])
            if self._mode in ("semua", "pengeluaran"):
                nilai_maks = max(nilai_maks, d["keluar"])
        nilai_maks = max(nilai_maks, 100_000)
        # Bulatkan batas atas ke angka rapi agar grid mudah dibaca
        skala = 10 ** max(0, len(str(int(nilai_maks))) - 2)
        y_max = math.ceil(nilai_maks * 1.15 / skala) * skala

        # Grid horizontal + label sumbu Y
        langkah_grid = 4
        for i in range(langkah_grid + 1):
            frac = i / langkah_grid
            gy = pad_t + plot_h - frac * plot_h
            val = y_max * frac
            c.create_line(
                pad_l,
                gy,
                pad_l + plot_w,
                gy,
                fill=BORDER if i == 0 else CELL_BORDER,
                dash=() if i == 0 else (3, 3),
            )
            c.create_text(
                pad_l - 8,
                gy,
                text=_format_ringkas_rp(val),
                fill=MUTED,
                font=self._font_axis,
                anchor="e",
            )

        n = len(self._seri_bulanan)
        xs = (
            [pad_l + plot_w / 2]
            if n == 1
            else [pad_l + (plot_w * i) / (n - 1) for i in range(n)]
        )

        def y_pos(val):
            return pad_t + plot_h - (val / y_max) * plot_h

        pts_masuk = [
            (xs[i], y_pos(d["masuk"])) for i, d in enumerate(self._seri_bulanan)
        ]
        pts_keluar = [
            (xs[i], y_pos(d["keluar"])) for i, d in enumerate(self._seri_bulanan)
        ]
        self._titik_koordinat = [
            (xs[i], pts_masuk[i][1], pts_keluar[i][1]) for i in range(n)
        ]

        # Area lembut jika hanya menampilkan 1 seri agar visualnya bersih
        base_y = pad_t + plot_h
        if self._mode == "pemasukan" and n >= 2:
            poly = (
                [xs[0], base_y]
                + [coord for p in pts_masuk for coord in p]
                + [xs[-1], base_y]
            )
            c.create_polygon(*poly, fill="#EBF5F8", outline="")
        elif self._mode == "pengeluaran" and n >= 2:
            poly = (
                [xs[0], base_y]
                + [coord for p in pts_keluar for coord in p]
                + [xs[-1], base_y]
            )
            c.create_polygon(*poly, fill="#FDF0EE", outline="")

        # Garis panduan vertikal saat hover
        if self._hover_idx is not None and 0 <= self._hover_idx < n:
            hx = xs[self._hover_idx]
            c.create_line(hx, pad_t, hx, base_y, fill=SLATE, dash=(3, 3), width=1.5)

        # Gambar garis & titik data
        if self._mode in ("semua", "pemasukan") and n >= 2:
            c.create_line(
                *[coord for p in pts_masuk for coord in p],
                fill=TEAL,
                width=2.5,
                smooth=False,
            )
        if self._mode in ("semua", "pengeluaran") and n >= 2:
            c.create_line(
                *[coord for p in pts_keluar for coord in p],
                fill=EXPENSE,
                width=2.5,
                smooth=False,
            )

        # Cari indeks bulan pengeluaran tertinggi untuk ditandai
        idx_puncak = max(range(n), key=lambda i: self._seri_bulanan[i]["keluar"])
        ada_puncak = self._seri_bulanan[idx_puncak]["keluar"] > 0

        # Label sumbu X (lewati sebagian bila terlalu padat)
        step_lbl = 1 if n <= 8 else (2 if n <= 16 else 3)
        for i, d in enumerate(self._seri_bulanan):
            if i % step_lbl == 0 or i == n - 1 or (ada_puncak and i == idx_puncak):
                is_peak = (
                    ada_puncak
                    and i == idx_puncak
                    and self._mode in ("semua", "pengeluaran")
                )
                c.create_text(
                    xs[i],
                    base_y + 14,
                    text=_format_bulan_pendek(d["ym"]),
                    fill=EXPENSE if is_peak else MUTED,
                    font=self._font_bold if is_peak else self._font_axis,
                )

        for i in range(n):
            is_hov = i == self._hover_idx
            if self._mode in ("semua", "pemasukan"):
                px, py = pts_masuk[i]
                r = 6 if is_hov else 4
                c.create_oval(
                    px - r, py - r, px + r, py + r, fill=TEAL, outline=SURFACE, width=2
                )
            if self._mode in ("semua", "pengeluaran"):
                px, py = pts_keluar[i]
                is_peak = ada_puncak and i == idx_puncak
                r = 6.5 if (is_hov or is_peak) else 4
                c.create_oval(
                    px - r,
                    py - r,
                    px + r,
                    py + r,
                    fill=EXPENSE,
                    outline=SURFACE,
                    width=2,
                )

        # Label penanda bulan pengeluaran tertinggi
        if (
            ada_puncak
            and self._mode in ("semua", "pengeluaran")
            and self._hover_idx is None
        ):
            px, py = pts_keluar[idx_puncak]
            teks_puncak = f"Tertinggi: {_format_ringkas_rp(self._seri_bulanan[idx_puncak]['keluar'])}"
            bw = self._font_bold.measure(teks_puncak) + 14
            bh = 20
            bx = min(max(px - bw / 2, pad_l + 2), w - pad_r - bw - 2)
            by = max(pad_t - 4, py - bh - 10)
            pts_pill = _titik_sudut_bulat(bx, by, bx + bw, by + bh, 7)
            c.create_polygon(*pts_pill, fill=RED_SOFT, outline=EXPENSE, width=1)
            c.create_text(
                bx + bw / 2,
                by + bh / 2,
                text=teks_puncak,
                fill=EXPENSE,
                font=self._font_bold,
            )

        # Tooltip melayang saat hover
        if self._hover_idx is not None and 0 <= self._hover_idx < n:
            d = self._seri_bulanan[self._hover_idx]
            hx = xs[self._hover_idx]
            selisih = d["masuk"] - d["keluar"]
            baris = [
                (_format_bulan_panjang(d["ym"]), self._font_tip_b, "#FFFFFF"),
                (f"Masuk : {rupiah(d['masuk'])}", self._font_tip, "#9AD8EC"),
                (f"Keluar: {rupiah(d['keluar'])}", self._font_tip, "#F9B8AC"),
                (f"Selisih: {rupiah(selisih)}", self._font_tip_b, "#FFFFFF"),
            ]
            tw = max(f.measure(t) for t, f, _ in baris) + 20
            th = len(baris) * 17 + 12
            tx = hx + 14 if hx + 14 + tw < w - 8 else hx - tw - 14
            tx = max(pad_l, min(tx, w - tw - 8))
            ty = pad_t + 6
            pts_tip = _titik_sudut_bulat(tx, ty, tx + tw, ty + th, 9)
            c.create_polygon(*pts_tip, fill=NAVY, outline=PRIMARY, width=1)
            for idx_b, (t, f, col) in enumerate(baris):
                c.create_text(
                    tx + 10, ty + 14 + idx_b * 17, text=t, fill=col, font=f, anchor="w"
                )

    def _on_motion(self, event):
        if not self._titik_koordinat:
            return
        idx_terdekat = min(
            range(len(self._titik_koordinat)),
            key=lambda i: abs(self._titik_koordinat[i][0] - event.x),
        )
        if (
            abs(self._titik_koordinat[idx_terdekat][0] - event.x) > 60
            and len(self._titik_koordinat) > 1
        ):
            idx_baru = None
        else:
            idx_baru = idx_terdekat
        if idx_baru != self._hover_idx:
            self._hover_idx = idx_baru
            self._gambar_grafik()

    def _on_leave(self, _event=None):
        if self._hover_idx is not None:
            self._hover_idx = None
            self._gambar_grafik()


class AplikasiKeuangan(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MyCLog's | Ringkasan Keuangan Pribadi")
        self.geometry("1180x840")
        self.minsize(920, 680)
        self.configure(bg=BG)
        self.conn = koneksi()
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS anggaran ("
            "bulan TEXT NOT NULL, kategori TEXT NOT NULL, jumlah INTEGER NOT NULL, "
            "PRIMARY KEY (bulan, kategori))"
        )
        self.conn.commit()
        self.semua_data = []
        self._tab_aktif = "riwayat"
        self._atur_style()
        self._bangun_tata_letak()
        self._latar = LatarGradien(self)
        self._latar.place(x=0, y=0, relwidth=1, relheight=1)
        # Canvas memiliki metode lower() untuk menurunkan tag gambar,
        # bukan untuk mengatur urutan widget. Gunakan perintah stacking Tk.
        self.tk.call("lower", self._latar._w)
        self.muat_data()
        self.protocol("WM_DELETE_WINDOW", self.tutup)
        self.bind("<Configure>", self._on_resize_root)
        self.after(100, self._sapu_bg_gradien)

    def _atur_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Vertical.TScrollbar",
            background=SOFT,
            troughcolor=SURFACE,
            bordercolor=SURFACE,
            arrowsize=12,
        )
        style.configure(
            "Rentang.TCombobox",
            foreground=PRIMARY,
            fieldbackground=PALE,
            background=PALE,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=(9, 5),
            arrowsize=12,
        )
        style.map(
            "Rentang.TCombobox",
            fieldbackground=[("readonly", PALE), ("focus", "#DCE9F5")],
            foreground=[("readonly", PRIMARY)],
            selectbackground=[("readonly", PALE)],
            selectforeground=[("readonly", PRIMARY)],
        )

    def _bangun_tata_letak(self):
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(fill="both", expand=True, padx=28, pady=22)
        self._buat_header()

        # Grid terpadu 3 kolom seragam agar kartu TOTAL PEMASUKAN dan panel Tambah transaksi selalu sejajar.
        self.grid_utama = tk.Frame(self.main, bg=BG)
        self.grid_utama.pack(fill="both", expand=True)
        for col in range(3):
            self.grid_utama.columnconfigure(col, weight=1, uniform="kolom")
        self.grid_utama.rowconfigure(0, weight=0)
        self.grid_utama.rowconfigure(1, weight=1)

        self._buat_kartu_ringkasan()
        self._buat_konten()

    def _buat_header(self):
        row = tk.Frame(self.main, bg=BG)
        row.pack(fill="x", pady=(0, 18))

        kiri = tk.Frame(row, bg=BG)
        kiri.pack(side="left", fill="x", expand=True)

        brand_row = tk.Frame(kiri, bg=BG)
        brand_row.pack(anchor="w", pady=(0, 6))
        logo_path = os.path.normpath(os.path.join(FOLDER_APP, "..", "assets", "img", "logo.png"))
        try:
            self._logo_img = _muat_logo(logo_path, 44)  # simpan referensi agar tidak dihapus GC
            logo = tk.Label(brand_row, image=self._logo_img, bg=BG, cursor="hand2")
        except Exception as exc:
            print(f"[Logo] Gagal memuat {logo_path}: {exc}")
            logo = tk.Label(
                brand_row, text="▣", bg=PRIMARY, fg="#FFFFFF",
                font=(FONT, 11, "bold"), padx=9, pady=4, cursor="hand2",
            )
        logo.bind("<Button-1>", lambda _e: self.muat_data())
        logo.pack(side="left", padx=(0, 10))
        tk.Label(
            brand_row,
            text="MyCLog's",
            bg=BG,
            fg=TEAL,
            font=(FONT, 12, "bold"),
        ).pack(side="left")

        tk.Label(
            kiri, text="Ringkasan Keuangan", bg=BG, fg=INK, font=(FONT, 20, "bold")
        ).pack(anchor="w")
        tk.Label(
            kiri,
            text="Catat transaksi harian dan pantau arus kas bulanan.",
            bg=BG,
            fg=MUTED,
            font=(FONT, 14),
        ).pack(anchor="w", pady=(2, 0))

        actions = tk.Frame(row, bg=BG)
        actions.pack(side="right", anchor="s", pady=(10, 0))
        self.btn_header_analisis = self.tombol(
            actions,
            "▥  Analisis Grafik",
            lambda: self._pilih_tab("analisis"),
            PRIMARY,
            "#FFFFFF",
            radius=11,
            padx=14,
            pady=8,
        )
        self.btn_header_analisis.pack(side="left", padx=(0, 8))
        self.tombol(
            actions,
            "◎  Anggaran",
            self._buka_anggaran,
            SURFACE,
            PRIMARY,
            border=BORDER,
            radius=11,
            padx=13,
            pady=8,
        ).pack(side="left", padx=(0, 8))
        self.tombol(
            actions,
            f"▦  {date.today().strftime('%d %b %Y')}",
            lambda: self._set_status("Tanggal transaksi diatur di kolom tanggal."),
            SURFACE,
            INK,
            border=BORDER,
            radius=11,
            padx=13,
            pady=8,
        ).pack(side="left")

    def _buat_kartu_ringkasan(self):
        self.var_masuk = tk.StringVar(value="Rp 0")
        self.var_keluar = tk.StringVar(value="Rp 0")
        self.var_saldo = tk.StringVar(value="Rp 0")
        self.var_masuk_count = tk.StringVar(value="0 transaksi")
        self.var_keluar_count = tk.StringVar(value="0 transaksi")
        self.var_analisis = tk.StringVar(value="Belum ada arus kas")

        cards = [
            (
                "TOTAL PEMASUKAN",
                self.var_masuk,
                self.var_masuk_count,
                TEAL,
                "↗",
                SURFACE,
                BORDER,
                GREEN_SOFT,
            ),
            (
                "TOTAL PENGELUARAN",
                self.var_keluar,
                self.var_keluar_count,
                EXPENSE,
                "↘",
                SURFACE,
                BORDER,
                RED_SOFT,
            ),
            (
                "SALDO BERSIH",
                self.var_saldo,
                self.var_analisis,
                "#FFFFFF",
                "▣",
                PRIMARY,
                NAVY,
                TEAL,
            ),
        ]
        self.cards = []
        for i, (
            title,
            value,
            badge_var,
            color,
            icon,
            fill,
            border,
            badge_bg,
        ) in enumerate(cards):
            card = KartuBulat(
                self.grid_utama,
                fill=fill,
                border=border,
                radius=16,
                border_width=1,
                padx=18,
                pady=15,
                fit_height=True,
                bg_outer=BG,
            )
            card.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=(0, 14 if i < 2 else 0),
                pady=(0, 14),
            )
            inner = card.inner
            top = tk.Frame(inner, bg=fill)
            top.pack(fill="x")
            tk.Label(
                top,
                text=title,
                bg=fill,
                fg="#D7E4EE" if i == 2 else MUTED,
                font=(FONT, 8, "bold"),
            ).pack(side="left")

            icon_pill = KartuBulat(
                top,
                fill=badge_bg,
                border=badge_bg,
                radius=8,
                border_width=0,
                padx=7,
                pady=2,
                fit_height=True,
                fit_width=True,
                bg_outer=fill,
            )
            icon_pill.pack(side="right")
            tk.Label(
                icon_pill.inner,
                text=icon,
                bg=badge_bg,
                fg=color,
                font=(FONT, 11, "bold"),
            ).pack()

            tk.Label(
                inner, textvariable=value, bg=fill, fg=color, font=(FONT, 18, "bold")
            ).pack(anchor="w", pady=(10, 8))

            sub_pill = KartuBulat(
                inner,
                fill=badge_bg,
                border=badge_bg,
                radius=8,
                border_width=0,
                padx=9,
                pady=3,
                fit_height=True,
                fit_width=True,
                bg_outer=fill,
            )
            sub_pill.pack(anchor="w")
            tk.Label(
                sub_pill.inner,
                textvariable=badge_var,
                bg=badge_bg,
                fg="#F1F6FA" if i == 2 else color,
                font=(FONT, 8, "bold"),
            ).pack()

            self.cards.append(card)
            self._pasang_efek_kartu(card, is_hero=(i == 2))

    @staticmethod
    def _pasang_efek_kartu(card, is_hero=False):
        normal = NAVY if is_hero else BORDER
        hover = SLATE if is_hero else CYAN
        card.bind("<Enter>", lambda _e, w=card, h=hover: w.set_border(h, 2))
        card.bind("<Leave>", lambda _e, w=card, n=normal: w.set_border(n, 1))

    def _buat_konten(self):
        self.panel_form = KartuBulat(
            self.grid_utama,
            fill=SURFACE,
            border=BORDER,
            radius=16,
            border_width=1,
            padx=18,
            pady=16,
            bg_outer=BG,
        )
        self.panel_form.grid(row=1, column=0, sticky="nsew", padx=(0, 14))
        self._buat_form()

        self.panel_riwayat = KartuBulat(
            self.grid_utama,
            fill=SURFACE,
            border=BORDER,
            radius=16,
            border_width=1,
            padx=18,
            pady=16,
            bg_outer=BG,
        )
        self.panel_riwayat.grid(row=1, column=1, columnspan=2, sticky="nsew")
        self._buat_panel_kanan()

    def _buat_form(self):
        panel = self.panel_form.inner
        tk.Label(
            panel, text="Tambah transaksi", bg=SURFACE, fg=INK, font=(FONT, 12, "bold")
        ).pack(anchor="w", pady=(0, 2))
        tk.Label(
            panel,
            text="Catat pemasukan atau pengeluaran baru",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8),
        ).pack(anchor="w", pady=(0, 13))

        seg_wrap = KartuBulat(
            panel,
            fill=PALE,
            border=PALE,
            radius=11,
            border_width=0,
            padx=4,
            pady=4,
            fit_height=True,
            bg_outer=SURFACE,
        )
        seg_wrap.pack(fill="x", pady=(0, 14))
        seg = seg_wrap.inner
        seg.columnconfigure(0, weight=1, uniform="seg")
        seg.columnconfigure(1, weight=1, uniform="seg")

        self.var_jenis = tk.StringVar(value="pengeluaran")
        self.type_buttons = {}
        for idx, (jenis, label) in enumerate(
            (("pemasukan", "Pemasukan"), ("pengeluaran", "Pengeluaran"))
        ):
            b = TombolBulat(
                seg,
                label,
                command=lambda j=jenis: self._pilih_jenis(j),
                bg=PALE,
                fg=MUTED,
                radius=8,
                padx=6,
                pady=7,
                font=(FONT, 8, "bold"),
                expand=True,
            )
            b.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 4, 0))
            self.type_buttons[jenis] = b
        self._pilih_jenis("pengeluaran")

        self.var_kategori = tk.StringVar()
        self.var_jumlah = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=str(date.today()))
        self.var_catatan = tk.StringVar()

        self.entry_kategori = self._buat_field(
            panel, "Kategori", "mis. makan, transport", self.var_kategori
        )
        grid = tk.Frame(panel, bg=SURFACE)
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="fgrid")
        grid.columnconfigure(1, weight=1, uniform="fgrid")
        self.entry_jumlah = self._buat_field(
            grid, "Jumlah (Rp)", "Rp 0", self.var_jumlah, 0, 0
        )
        self.entry_tanggal = self._buat_field(
            grid, "Tanggal", "YYYY-MM-DD", self.var_tanggal, 0, 1,
            action=lambda: self._buka_datepicker(),
        )
        self.entry_tanggal.bind(
            "<Button-1>", lambda _event: self._buka_datepicker()
        )
        self.entry_catatan = self._buat_field(
            panel, "Catatan (opsional)", "Tambahkan catatan...", self.var_catatan
        )

        tk.Frame(panel, bg=SURFACE).pack(fill="both", expand=True)
        self.submit_button = TombolBulat(
            panel,
            "Simpan transaksi",
            self.tambah,
            bg=PRIMARY,
            fg="#FFFFFF",
            radius=11,
            padx=12,
            pady=11,
            expand=True,
        )
        self.submit_button.pack(fill="x", pady=(8, 4))
        tk.Label(
            panel,
            text="Ctrl + Enter untuk simpan cepat",
            bg=SURFACE,
            fg=SLATE,
            font=(FONT, 8),
        ).pack(pady=(2, 0))
        self.bind("<Control-Return>", self._enter_tambah)

    def _buat_field(self, parent, label, placeholder, variable, row=None, column=None, action=None):
        cell = tk.Frame(parent, bg=SURFACE)
        if row is None:
            cell.pack(fill="x", pady=(0, 10))
        else:
            cell.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=(0 if column == 0 else 8, 0),
                pady=(0, 10),
            )
        tk.Label(cell, text=label, bg=SURFACE, fg=MUTED, font=(FONT, 8, "bold")).pack(
            anchor="w", pady=(0, 4)
        )

        box = KartuBulat(
            cell,
            fill=SURFACE,
            border=BORDER,
            radius=10,
            border_width=1,
            padx=10,
            pady=7,
            fit_height=True,
            bg_outer=SURFACE,
        )
        box.pack(fill="x")
        entry = tk.Entry(
            box.inner,
            textvariable=variable,
            bg=SURFACE,
            fg=INK,
            insertbackground=PRIMARY,
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=(FONT, 9),
        )
        if action:
            entry.pack(side="left", fill="x", expand=True)
            tk.Button(
                box.inner, text="▣", command=action,
                bg=SURFACE, fg=PRIMARY, activebackground=PALE,
                activeforeground=PRIMARY, relief="flat", bd=0,
                cursor="hand2", font=(FONT, 10, "bold"), padx=2,
            ).pack(side="right")
        else:
            entry.pack(fill="x")
        entry._placeholder = placeholder
        entry._box = box
        if not variable.get():
            entry.insert(0, placeholder)
            entry.configure(fg=SLATE)
        entry.bind("<FocusIn>", lambda _e, w=entry: self._hapus_placeholder(w))
        entry.bind("<FocusOut>", lambda _e, w=entry: self._pasang_placeholder(w))
        return entry

    @staticmethod
    def _hapus_placeholder(entry):
        if hasattr(entry, "_box"):
            entry._box.set_border(CYAN, 1.5)
        if entry.get() == getattr(entry, "_placeholder", None):
            entry.delete(0, "end")
            entry.configure(fg=INK)

    @staticmethod
    def _pasang_placeholder(entry):
        if hasattr(entry, "_box"):
            entry._box.set_border(BORDER, 1)
        if not entry.get().strip():
            entry.insert(0, entry._placeholder)
            entry.configure(fg=SLATE)

    def _buka_datepicker(self):
        popup = getattr(self, "_date_picker", None)
        if popup is not None:
            try:
                if popup.win.winfo_exists():
                    popup.win.lift()
                    popup.win.focus_force()
                    return
            except tk.TclError:
                pass
        self._date_picker = KalenderDatePicker(
            self.entry_tanggal,
            self.var_tanggal,
            owner=self,
            on_select=lambda: self.entry_tanggal.configure(fg=INK),
        )

    def _pilih_jenis(self, jenis):
        self.var_jenis.set(jenis)
        for key, button in self.type_buttons.items():
            aktif = key == jenis
            button.set_colors(PRIMARY if aktif else PALE, "#FFFFFF" if aktif else MUTED)

    def _buat_panel_kanan(self):
        panel = self.panel_riwayat.inner

        # Baris tab di bagian atas panel kanan: Riwayat | Analisis Grafik
        tab_bar = tk.Frame(panel, bg=SURFACE)
        tab_bar.pack(fill="x", pady=(0, 8))

        tab_seg = KartuBulat(
            tab_bar,
            fill=PALE,
            border=PALE,
            radius=10,
            border_width=0,
            padx=4,
            pady=4,
            fit_height=True,
            fit_width=True,
            bg_outer=SURFACE,
        )
        tab_seg.pack(side="left")
        self._tab_buttons = {}
        for key, label in (
            ("riwayat", "☷  Riwayat Transaksi"),
            ("analisis", "▥  Analisis Grafik"),
        ):
            b = TombolBulat(
                tab_seg.inner,
                label,
                command=lambda k=key: self._pilih_tab(k),
                bg=PRIMARY if key == "riwayat" else PALE,
                fg="#FFFFFF" if key == "riwayat" else MUTED,
                radius=8,
                padx=12,
                pady=6,
                font=(FONT, 8, "bold"),
            )
            b.pack(side="left", padx=(0 if key == "riwayat" else 4, 0))
            self._tab_buttons[key] = b

        self.status_wrap = KartuBulat(
            tab_bar,
            fill=GREEN_SOFT,
            border=GREEN_SOFT,
            radius=8,
            border_width=0,
            padx=9,
            pady=4,
            fit_height=True,
            fit_width=True,
            bg_outer=SURFACE,
        )
        self.status_wrap.pack(side="right")
        self.status_label = tk.Label(
            self.status_wrap.inner,
            text="● Siap",
            bg=GREEN_SOFT,
            fg=TEAL,
            font=(FONT, 8, "bold"),
        )
        self.status_label.pack()

        # Kontainer view yang bisa berganti antara Riwayat dan Analisis Grafik
        self._view_host = tk.Frame(panel, bg=SURFACE)
        self._view_host.pack(fill="both", expand=True)

        self._view_riwayat = tk.Frame(self._view_host, bg=SURFACE)
        self._buat_riwayat(self._view_riwayat)

        self._view_analisis = GrafikAnalisis(self._view_host)

        self._pilih_tab("riwayat")

    def _pilih_tab(self, key):
        self._tab_aktif = key
        for k, b in self._tab_buttons.items():
            aktif = k == key
            b.set_colors(PRIMARY if aktif else PALE, "#FFFFFF" if aktif else MUTED)

        if key == "riwayat":
            self._view_analisis.pack_forget()
            self._view_riwayat.pack(fill="both", expand=True)
        else:
            self._view_riwayat.pack_forget()
            self._view_analisis.pack(fill="both", expand=True)
            self._view_analisis.perbarui(self.semua_data)

    def _buat_riwayat(self, panel):
        top = tk.Frame(panel, bg=SURFACE)
        top.pack(fill="x", pady=(0, 10))

        title_area = tk.Frame(top, bg=SURFACE)
        title_area.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_area,
            text="Daftar Transaksi",
            bg=SURFACE,
            fg=INK,
            font=(FONT, 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_area,
            text="Klik dua kali baris untuk melihat detail transaksi.",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8),
        ).pack(anchor="w", pady=(2, 0))

        actions = tk.Frame(top, bg=SURFACE)
        actions.pack(side="right", anchor="n")
        self.tombol(
            actions,
            "Hapus terpilih",
            self.hapus,
            RED_SOFT,
            EXPENSE,
            border="#F2C8C0",
            radius=10,
            padx=11,
            pady=7,
        ).pack(side="left", padx=(0, 7))
        self.tombol(
            actions,
            "Ekspor Excel",
            self.ekspor,
            PALE,
            PRIMARY,
            border=BORDER,
            radius=10,
            padx=11,
            pady=7,
        ).pack(side="left")

        search_box = KartuBulat(
            panel,
            fill=SURFACE,
            border=BORDER,
            radius=10,
            border_width=1,
            padx=10,
            pady=7,
            fit_height=True,
            bg_outer=SURFACE,
        )
        search_box.pack(fill="x", pady=(0, 10))
        search_row = search_box.inner
        tk.Label(search_row, text="⌕", bg=SURFACE, fg=MUTED, font=(FONT, 11)).pack(
            side="left", padx=(0, 6)
        )
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_: self._render_tabel())
        search = tk.Entry(
            search_row,
            textvariable=self.var_cari,
            bg=SURFACE,
            fg=SLATE,
            insertbackground=PRIMARY,
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=(FONT, 9),
        )
        search.pack(side="left", fill="x", expand=True)
        search._placeholder = "Cari kategori atau catatan..."
        search._box = search_box
        search.insert(0, search._placeholder)
        search.bind("<FocusIn>", lambda _e: self._hapus_placeholder(search))
        search.bind("<FocusOut>", lambda _e: self._pasang_placeholder(search))

        table_wrap = KartuBulat(
            panel,
            fill=SURFACE,
            border=BORDER,
            radius=12,
            border_width=1,
            padx=7,
            pady=7,
            bg_outer=SURFACE,
        )
        table_wrap.pack(fill="both", expand=True)
        cols = [
            ("No", "NO", 52, 0, "center"),
            ("id", "ID", 52, 0, "center"),
            ("tanggal", "TANGGAL", 102, 0, "center"),
            ("jenis", "JENIS", 102, 0, "center"),
            ("kategori", "KATEGORI", 86, 1, "w"),
            ("jumlah", "JUMLAH", 124, 0, "e"),
            ("catatan", "CATATAN", 100, 2, "w"),
        ]
        self.tabel = TabelCanvas(table_wrap.inner, cols)
        self.tabel.pack(fill="both", expand=True)
        self.tabel.bind_double_click(self._detail_transaksi)

        self.footer_count = tk.StringVar(value="Menampilkan 0 transaksi")
        tk.Label(
            panel,
            textvariable=self.footer_count,
            bg=SURFACE,
            fg=MUTED,
            anchor="w",
            font=(FONT, 8),
            pady=4,
        ).pack(fill="x", side="bottom", pady=(6, 0))

    def tombol(
        self, parent, text, command, bg, fg, border=None, radius=10, padx=13, pady=8
    ):
        return TombolBulat(
            parent,
            text,
            command=command,
            bg=bg,
            fg=fg,
            border=border,
            radius=radius,
            padx=padx,
            pady=pady,
            font=(FONT, 8, "bold"),
        )

    def _render_tabel(self):
        if not hasattr(self, "tabel"):
            return
        query = self.var_cari.get().strip().lower()
        if query == "cari kategori atau catatan...":
            query = ""
        shown = [
            r
            for r in self.semua_data
            if not query
            or query in str(r[3]).lower()
            or query in str(r[5] or "").lower()
        ]
        rows_data = [
            ((no, r[0], r[1], r[2].capitalize(), r[3], rupiah(r[4]), r[5] or "-"), r[2])
            for no, r in enumerate(shown, 1)
        ]
        self.tabel.set_rows(rows_data)
        self.footer_count.set(
            f"Menampilkan {len(shown)} dari {len(self.semua_data)} transaksi"
        )

    def muat_data(self):
        self.semua_data = self.conn.execute(
            "SELECT id, tanggal, jenis, kategori, jumlah, catatan "
            "FROM transaksi ORDER BY tanggal DESC, id DESC"
        ).fetchall()
        masuk = sum(r[4] for r in self.semua_data if r[2] == "pemasukan")
        keluar = sum(r[4] for r in self.semua_data if r[2] == "pengeluaran")
        saldo = masuk - keluar
        self.var_masuk.set(rupiah(masuk))
        self.var_keluar.set(rupiah(keluar))
        self.var_saldo.set(rupiah(saldo))
        self.var_masuk_count.set(
            f"{sum(1 for r in self.semua_data if r[2] == 'pemasukan')} transaksi"
        )
        self.var_keluar_count.set(
            f"{sum(1 for r in self.semua_data if r[2] == 'pengeluaran')} transaksi"
        )

        if masuk == 0 and keluar == 0:
            self.var_analisis.set("Belum ada transaksi")
        elif masuk > 0:
            rasio = round((saldo / masuk) * 100)
            status = "Surplus · Hemat" if saldo >= 0 else "Defisit"
            self.var_analisis.set(f"{status} {abs(rasio)}%")
        else:
            self.var_analisis.set("Defisit · Tanpa pemasukan")
        self._render_tabel()
        if hasattr(self, "_view_analisis"):
            self._view_analisis.perbarui(self.semua_data)

    @staticmethod
    def _nilai_bersih(var, placeholder):
        val = var.get().strip()
        return "" if val == placeholder else val

    def tambah(self):
        raw_amount = (
            self._nilai_bersih(self.var_jumlah, "Rp 0")
            .lower()
            .replace("rp", "")
            .replace(".", "")
            .replace(",", "")
            .replace(" ", "")
        )
        try:
            jumlah = int(raw_amount)
            if jumlah <= 0:
                raise ValueError
        except ValueError:
            self._set_status("Jumlah harus angka lebih dari nol", error=True)
            messagebox.showerror(
                "Jumlah belum valid", "Masukkan nominal berupa angka lebih dari 0."
            )
            self.var_jumlah.set("")
            if self.focus_get() is not self.entry_jumlah:
                self._pasang_placeholder(self.entry_jumlah)
            return
        tanggal = self._nilai_bersih(self.var_tanggal, "YYYY-MM-DD") or str(
            date.today()
        )
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError:
            self._set_status("Format tanggal perlu diperiksa", error=True)
            messagebox.showerror(
                "Tanggal tidak valid", "Gunakan format YYYY-MM-DD, misalnya 2026-12-01."
            )
            return
        kategori = (
            self._nilai_bersih(self.var_kategori, "mis. makan, transport") or "lainnya"
        )
        catatan = self._nilai_bersih(self.var_catatan, "Tambahkan catatan...")
        self.conn.execute(
            "INSERT INTO transaksi (tanggal, jenis, kategori, jumlah, catatan) VALUES (?,?,?,?,?)",
            (tanggal, self.var_jenis.get(), kategori, jumlah, catatan),
        )
        self.conn.commit()
        self.var_kategori.set("")
        self.var_jumlah.set("")
        self.var_catatan.set("")
        fokus = self.focus_get()
        for entry in (self.entry_kategori, self.entry_jumlah, self.entry_catatan):
            if fokus is not entry:
                self._pasang_placeholder(entry)
        self.muat_data()
        self._set_status(f"Transaksi {self.var_jenis.get()} tersimpan")
        if self.tabel.row_count():
            self.tabel.highlight_first()
            if getattr(self, "_highlight_job", None):
                try:
                    self.after_cancel(self._highlight_job)
                except tk.TclError:
                    pass
            self._highlight_job = self.after(1200, self.tabel.restore_first)

    def hapus(self):
        selected = self.tabel.selected_values()
        if not selected:
            self._set_status("Pilih transaksi pada tabel dahulu", error=True)
            messagebox.showwarning(
                "Belum ada pilihan", "Pilih satu atau beberapa transaksi pada tabel."
            )
            return
        if not messagebox.askyesno(
            "Konfirmasi hapus", f"Hapus {len(selected)} transaksi terpilih?"
        ):
            return
        for vals in selected:
            self.conn.execute("DELETE FROM transaksi WHERE id=?", (vals[1],))
        self.conn.commit()
        self.muat_data()
        self._set_status(f"{len(selected)} transaksi dihapus")

    def ekspor(self):
        try:
            hasil = ekspor_excel(self.conn)
            self._set_status("File Excel diekspor")
            messagebox.showinfo("Ekspor berhasil", f"Data diekspor ke berkas:\n{hasil}")
        except Exception as exc:
            self._set_status("Ekspor gagal", error=True)
            messagebox.showerror("Ekspor gagal", str(exc))

    def _detail_transaksi(self):
        selected = self.tabel.selected_values()
        if not selected:
            return
        vals = selected[0]
        messagebox.showinfo(
            "Detail transaksi",
            f"Tanggal: {vals[2]}\nJenis: {vals[3]}\nKategori: {vals[4]}\nJumlah: {vals[5]}\nCatatan: {vals[6]}",
        )

    def _set_status(self, text, error=False):
        bg = RED_SOFT if error else GREEN_SOFT
        fg = EXPENSE if error else TEAL
        self.status_wrap.set_fill(bg)
        self.status_label.configure(text=f"● {text}", bg=bg, fg=fg)

    def _sapu_bg_gradien(self):
        """Sesuaikan widget yang memakai BG dengan warna di posisi masing-masing."""
        tinggi = max(self.winfo_height(), 1)
        y_root = self.winfo_rooty()

        def walk(widget):
            for child in widget.winfo_children():
                if isinstance(child, tk.Toplevel):
                    continue
                if isinstance(child, (tk.Frame, tk.Label, tk.Canvas)):
                    try:
                        sudah_disesuaikan = getattr(child, "_gradien", False)
                        warna_lama = str(child.cget("bg")).upper()
                        if sudah_disesuaikan or warna_lama == BG.upper():
                            y = child.winfo_rooty() - y_root + child.winfo_height() // 2
                            child.configure(bg=_warna_gradien(y, tinggi))
                            child._gradien = True
                    except tk.TclError:
                        pass
                walk(child)

        walk(self)

    def _on_resize_root(self, event):
        if event.widget is self and not getattr(self, "_gradien_tertunda", False):
            self._gradien_tertunda = True
            self.after_idle(self._jalankan_sapu_gradien)

    def _jalankan_sapu_gradien(self):
        self._gradien_tertunda = False
        self._sapu_bg_gradien()

    def _buka_anggaran(self):
        bulan_default = date.today().strftime("%Y-%m")
        win = tk.Toplevel(self)
        win.title("Anggaran bulanan | MyCLog's")
        win.geometry("760x560")
        win.minsize(650, 470)
        win.configure(bg=BG)
        win.transient(self)
        win.grab_set()

        header = tk.Frame(win, bg=PRIMARY)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Anggaran bulanan",
            bg=PRIMARY,
            fg="white",
            font=(FONT, 16, "bold"),
        ).pack(anchor="w", padx=22, pady=(17, 2))
        tk.Label(
            header,
            text="Tetapkan batas pengeluaran per kategori dan pantau pemakaiannya.",
            bg=PRIMARY,
            fg="#D7E4EE",
            font=(FONT, 9),
        ).pack(anchor="w", padx=22, pady=(0, 16))

        content = tk.Frame(win, bg=BG)
        content.pack(fill="both", expand=True, padx=18, pady=16)

        form = KartuBulat(
            content,
            fill=SURFACE,
            border=BORDER,
            radius=14,
            border_width=1,
            padx=14,
            pady=12,
            fit_height=True,
            bg_outer=BG,
        )
        form.pack(fill="x", pady=(0, 12))
        fields = form.inner
        fields.columnconfigure(0, weight=2)
        fields.columnconfigure(1, weight=1)
        fields.columnconfigure(2, weight=1)
        tk.Label(
            fields, text="Kategori", bg=SURFACE, fg=MUTED, font=(FONT, 8, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        tk.Label(
            fields,
            text="Batas anggaran (Rp)",
            bg=SURFACE,
            fg=MUTED,
            font=(FONT, 8, "bold"),
        ).grid(row=0, column=1, sticky="w", padx=8, pady=(0, 5))
        tk.Label(
            fields, text="Bulan", bg=SURFACE, fg=MUTED, font=(FONT, 8, "bold")
        ).grid(row=0, column=2, sticky="w", padx=(8, 0), pady=(0, 5))

        category_var = tk.StringVar()
        amount_var = tk.StringVar()
        month_var = tk.StringVar(value=bulan_default)

        def make_input(col, var, padx_cfg):
            b = KartuBulat(
                fields,
                fill=SURFACE,
                border=BORDER,
                radius=9,
                border_width=1,
                padx=9,
                pady=6,
                fit_height=True,
                bg_outer=SURFACE,
            )
            b.grid(row=1, column=col, sticky="ew", padx=padx_cfg)
            e = tk.Entry(
                b.inner,
                textvariable=var,
                bg=SURFACE,
                fg=INK,
                insertbackground=PRIMARY,
                relief="flat",
                bd=0,
                highlightthickness=0,
                font=(FONT, 9),
            )
            e.pack(fill="x")
            e.bind("<FocusIn>", lambda _ev, box=b: box.set_border(CYAN, 1.5))
            e.bind("<FocusOut>", lambda _ev, box=b: box.set_border(BORDER, 1))
            return e

        category_entry = make_input(0, category_var, 0)
        make_input(1, amount_var, 8)
        month_entry = make_input(2, month_var, (8, 0))

        table_frame = KartuBulat(
            content,
            fill=SURFACE,
            border=BORDER,
            radius=14,
            border_width=1,
            padx=7,
            pady=7,
            bg_outer=BG,
        )
        table_frame.pack(fill="both", expand=True)
        cols = [
            ("kategori", "KATEGORI", 140, 1, "w"),
            ("batas", "BATAS ANGGARAN", 130, 0, "e"),
            ("terpakai", "TERPAKAI", 120, 0, "e"),
            ("sisa", "SISA", 120, 0, "e"),
            ("progres", "PEMAKAIAN", 105, 0, "center"),
        ]
        tree = TabelCanvas(
            table_frame.inner, cols, empty_text="Belum ada anggaran untuk bulan ini."
        )
        tree.pack(fill="both", expand=True)

        status = tk.Label(
            content,
            text="Klik dua kali anggaran untuk mengubahnya.",
            bg=BG,
            fg=MUTED,
            font=(FONT, 8),
            anchor="w",
        )
        status.pack(fill="x", pady=(7, 0))

        displayed_month = [bulan_default]

        def refresh():
            month = month_var.get().strip()
            if len(month) != 7 or month[4:5] != "-":
                status.configure(
                    text="Format bulan harus YYYY-MM, misalnya 2026-12.", fg=EXPENSE
                )
                return
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                status.configure(
                    text="Bulan tidak valid. Gunakan format YYYY-MM.", fg=EXPENSE
                )
                return
            displayed_month[0] = month
            budgets = self.conn.execute(
                "SELECT kategori, jumlah FROM anggaran WHERE bulan=? ORDER BY kategori COLLATE NOCASE",
                (month,),
            ).fetchall()
            rows_data = []
            for category, limit in budgets:
                spent = self.conn.execute(
                    "SELECT COALESCE(SUM(jumlah),0) FROM transaksi "
                    "WHERE jenis='pengeluaran' AND LOWER(kategori)=LOWER(?) AND tanggal LIKE ?",
                    (category, month + "%"),
                ).fetchone()[0]
                remaining = limit - spent
                percent = round(spent * 100 / limit) if limit else 0
                tag = (
                    "lebih"
                    if spent > limit
                    else "peringatan"
                    if percent >= 80
                    else "aman"
                )
                rows_data.append(
                    (
                        (
                            category,
                            rupiah(limit),
                            rupiah(spent),
                            rupiah(remaining),
                            f"{percent}%",
                        ),
                        tag,
                    )
                )
            tree.set_rows(rows_data)
            status.configure(
                text=f"Anggaran bulan {month} · {len(budgets)} kategori. Klik dua kali baris untuk mengubah.",
                fg=MUTED,
            )

        def save_budget():
            category = category_var.get().strip()
            month = month_var.get().strip()
            try:
                datetime.strptime(month, "%Y-%m")
                raw_amt = (
                    amount_var.get()
                    .strip()
                    .lower()
                    .replace("rp", "")
                    .replace(".", "")
                    .replace(",", "")
                    .replace(" ", "")
                )
                amount = int(raw_amt)
                if amount <= 0 or not category:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Data anggaran belum valid",
                    "Isi kategori, bulan dengan format YYYY-MM, dan batas anggaran lebih dari 0.",
                    parent=win,
                )
                return
            exists = self.conn.execute(
                "SELECT 1 FROM anggaran WHERE bulan=? AND LOWER(kategori)=LOWER(?)",
                (month, category),
            ).fetchone()
            if exists:
                self.conn.execute(
                    "UPDATE anggaran SET jumlah=? WHERE bulan=? AND LOWER(kategori)=LOWER(?)",
                    (amount, month, category),
                )
            else:
                self.conn.execute(
                    "INSERT INTO anggaran (bulan,kategori,jumlah) VALUES (?,?,?)",
                    (month, category, amount),
                )
            self.conn.commit()
            amount_var.set("")
            category_var.set("")
            refresh()
            status.configure(text=f"Anggaran {category} tersimpan.", fg=TEAL)

        def load_selected():
            selection = tree.selected_values()
            if not selection:
                return
            category = selection[0][0]
            month_aktif = displayed_month[0]
            row = self.conn.execute(
                "SELECT jumlah FROM anggaran WHERE bulan=? AND kategori=?",
                (month_aktif, category),
            ).fetchone()
            if row:
                month_var.set(month_aktif)
                category_var.set(category)
                amount_var.set(str(row[0]))

        def delete_selected():
            selection = tree.selected_values()
            if not selection:
                messagebox.showwarning(
                    "Pilih anggaran", "Pilih anggaran yang ingin dihapus.", parent=win
                )
                return
            category = selection[0][0]
            month_aktif = displayed_month[0]
            if not messagebox.askyesno(
                "Hapus anggaran", f"Hapus anggaran kategori {category}?", parent=win
            ):
                return
            self.conn.execute(
                "DELETE FROM anggaran WHERE bulan=? AND kategori=?",
                (month_aktif, category),
            )
            self.conn.commit()
            month_var.set(month_aktif)
            refresh()
            status.configure(text=f"Anggaran {category} dihapus.", fg=TEAL)

        tree.bind_double_click(load_selected)
        month_entry.bind("<Return>", lambda _e: refresh())
        controls = tk.Frame(content, bg=BG)
        controls.pack(fill="x", pady=(11, 0))
        self.tombol(
            controls, "Simpan / perbarui", save_budget, PRIMARY, "#FFFFFF", radius=10
        ).pack(side="left")
        self.tombol(
            controls,
            "Hapus pilihan",
            delete_selected,
            RED_SOFT,
            EXPENSE,
            border="#F2C8C0",
            radius=10,
        ).pack(side="left", padx=8)
        self.tombol(
            controls, "Tutup", win.destroy, SURFACE, INK, border=BORDER, radius=10
        ).pack(side="right")
        refresh()
        category_entry.focus_set()

    def _enter_tambah(self, _event=None):
        self.tambah()
        return "break"

    def tutup(self):
        if getattr(self, "_highlight_job", None):
            try:
                self.after_cancel(self._highlight_job)
            except tk.TclError:
                pass
            self._highlight_job = None
        try:
            self.conn.close()
        finally:
            self.destroy()


def jalankan_gui():
    AplikasiKeuangan().mainloop()


if __name__ == "__main__":
    jalankan_gui()
