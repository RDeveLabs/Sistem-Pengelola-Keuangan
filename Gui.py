"""
KeuanganKu — GUI aplikasi keuangan pribadi berbasis Tkinter.
Jalankan dengan: python gui.py
"""
import math
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import date, datetime

from database import koneksi
from utils import rupiah
from eksport_excel import ekspor_excel

# Palet warna biru-navy modern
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


class KartuBulat(tk.Canvas):
    """Panel atau kartu bersudut membulat berbasis Canvas tanpa dependensi eksternal."""

    def __init__(self, parent, fill=SURFACE, border=BORDER, radius=16,
                 border_width=1, padx=0, pady=0, fit_height=False, fit_width=False, bg_outer=None):
        outer = bg_outer or parent.cget("bg")
        super().__init__(parent, bg=outer, highlightthickness=0, bd=0, width=1, height=1)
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
        self._shape_id = self.create_polygon(0, 0, 0, 0, fill=fill, outline=border, width=border_width)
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
        self.itemconfigure(self._shape_id, outline=self._border, width=self._border_width)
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

    def __init__(self, parent, text, command=None, bg=PRIMARY, fg="#FFFFFF",
                 border=None, radius=10, padx=14, pady=9,
                 font=("Segoe UI", 8, "bold"), expand=False):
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

        probe = tk.Label(parent, text=text, font=font)
        req_w = probe.winfo_reqwidth() + padx * 2
        req_h = probe.winfo_reqheight() + pady * 2
        probe.destroy()

        super().__init__(parent, width=1 if expand else req_w, height=req_h,
                         bg=outer, highlightthickness=0, bd=0, cursor="hand2")
        self._hover_color = self._campur(bg, SURFACE, 0.18) if bg != SURFACE else PALE
        self._shape_id = self.create_polygon(0, 0, 0, 0, fill=bg, outline=self._border, width=1)
        self._text_id = self.create_text(req_w / 2, req_h / 2, text=text, fill=fg, font=font)

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", lambda _e: self._animasi_warna(self._hover_color))
        self.bind("<Leave>", lambda _e: self._animasi_warna(self._base_color))
        self.bind("<Button-1>", self._on_click)

    @staticmethod
    def _campur(c1, c2, p):
        a = tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(c2[i:i + 2], 16) for i in (1, 3, 5))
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

    def set_colors(self, bg, fg, border=None):
        if self._animasi_job:
            try:
                self.after_cancel(self._animasi_job)
            except tk.TclError:
                pass
            self._animasi_job = None
        self._base_color = bg
        self._fg = fg
        self._border = border or bg
        self._hover_color = self._campur(bg, SURFACE, 0.18) if bg != PALE else "#DCE8F2"
        self._set_bg(bg)
        self.itemconfigure(self._text_id, fill=fg)

    def _animasi_warna(self, target):
        if self._animasi_job:
            try:
                self.after_cancel(self._animasi_job)
            except tk.TclError:
                pass
        start = self._current_bg
        a = tuple(int(start[i:i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(target[i:i + 2], 16) for i in (1, 3, 5))
        step = [0]

        def frame():
            if not self.winfo_exists():
                return
            step[0] += 1
            p = min(step[0] / 7, 1)
            color = "#%02x%02x%02x" % tuple(round(x + (y - x) * p) for x, y in zip(a, b))
            self._set_bg(color)
            if step[0] < 7:
                self._animasi_job = self.after(16, frame)
            else:
                self._animasi_job = None

        frame()

    def _on_click(self, _event=None):
        self._animasi_klik()
        if self._command:
            self._command()

    def _animasi_klik(self):
        if not self.winfo_exists():
            return
        highlight = self._campur(self._base_color, "#FFFFFF", 0.35)
        sequence = (highlight, self._base_color)

        def pulse(index=0):
            if index >= len(sequence) or not self.winfo_exists():
                return
            self._set_bg(sequence[index])
            self.after(70, lambda: pulse(index + 1))

        pulse()


class TabelCanvas(tk.Frame):
    """Tabel bergaris kisi rapi berbasis Canvas: cepat, sejajar sempurna, tanpa teks terpotong."""

    def __init__(self, parent, columns, row_height=38, header_height=40,
                 empty_text="Belum ada transaksi untuk ditampilkan."):
        super().__init__(parent, bg=SURFACE)
        # columns: [(key, title, base_width, weight, anchor), ...]
        self._columns = columns
        self._row_height = row_height
        self._header_height = header_height
        self._empty_text = empty_text
        self._rows = []
        self._selected = set()
        self._hover_idx = None
        self._last_clicked = None
        self._highlight_idx = None
        self._double_click_cb = None
        self._col_widths = [c[2] for c in columns]

        self._font_header = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self._font_body = tkfont.Font(family="Segoe UI", size=9)
        self._font_bold = tkfont.Font(family="Segoe UI", size=9, weight="bold")

        header_row = tk.Frame(self, bg=PALE)
        header_row.pack(fill="x", side="top")
        self._header_canvas = tk.Canvas(header_row, height=header_height, bg=PALE,
                                        highlightthickness=0, bd=0)
        self._header_canvas.pack(side="left", fill="x", expand=True)
        self._sb_corner = tk.Canvas(header_row, width=16, height=header_height, bg=PALE,
                                    highlightthickness=0, bd=0)
        self._sb_corner.pack(side="right", fill="y")

        body_row = tk.Frame(self, bg=SURFACE)
        body_row.pack(fill="both", expand=True)
        self._body_canvas = tk.Canvas(body_row, bg=SURFACE, highlightthickness=0, bd=0)
        self._scroll = ttk.Scrollbar(body_row, orient="vertical", command=self._on_scrollbar)
        self._body_canvas.configure(yscrollcommand=self._scroll.set)
        self._body_canvas.pack(side="left", fill="both", expand=True)
        self._scroll.pack(side="right", fill="y")

        self._body_canvas.bind("<Configure>", self._on_resize)
        self._body_canvas.bind("<Button-1>", self._on_click)
        self._body_canvas.bind("<Double-1>", self._on_double_click)
        self._body_canvas.bind("<Motion>", self._on_motion)
        self._body_canvas.bind("<Leave>", self._on_leave)
        self._body_canvas.bind("<MouseWheel>", self._on_mousewheel)

    def _on_scrollbar(self, *args):
        self._body_canvas.yview(*args)
        self._draw_body()

    def _compute_widths(self, total_w):
        fixed_sum = sum(c[2] for c in self._columns if c[3] == 0)
        flex_cols = [(i, c[2], c[3]) for i, c in enumerate(self._columns) if c[3] > 0]
        flex_min_sum = sum(c[1] for c in flex_cols)
        extra = total_w - fixed_sum - flex_min_sum
        weight_sum = sum(c[2] for c in flex_cols) or 1

        widths = [c[2] for c in self._columns]
        if extra >= 0:
            used_extra = 0
            for pos, (idx, base_w, weight) in enumerate(flex_cols):
                add = (extra - used_extra) if pos == len(flex_cols) - 1 else round(extra * weight / weight_sum)
                used_extra += add
                widths[idx] = base_w + add
        else:
            # Jika jendela sempit, kurangi kolom fleksibel secara proporsional tanpa memotong kolom NO/ID.
            avail_flex = max(len(flex_cols) * 50, total_w - fixed_sum)
            used = 0
            for pos, (idx, _base_w, weight) in enumerate(flex_cols):
                w_col = (avail_flex - used) if pos == len(flex_cols) - 1 else round(avail_flex * weight / weight_sum)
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
        self._col_widths = self._compute_widths(w)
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
            hc.create_text(tx, h / 2, text=title, fill=PRIMARY, font=self._font_header, anchor=t_anc)
            if idx < len(self._columns) - 1:
                hc.create_line(x + cw, 8, x + cw, h - 8, fill=BORDER)
            x += cw
        hc.create_line(0, h - 1, w, h - 1, fill=BORDER)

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
            ch = max(bc.winfo_height(), 120)
            bc.create_text(w / 2, ch / 2, text=self._empty_text,
                           fill=MUTED, font=self._font_body)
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
            for c_idx, (_key, _title, _base, _weight, anchor) in enumerate(self._columns):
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

                raw = str(vals[c_idx]) if c_idx < len(vals) else ""
                disp = self._potong_teks(raw, font_obj, cw - pad * 2)
                if anchor == "center":
                    tx, t_anc = x + cw / 2, "center"
                elif anchor == "e":
                    tx, t_anc = x + cw - pad, "e"
                else:
                    tx, t_anc = x + pad, "w"
                bc.create_text(tx, (y1 + y2) / 2, text=disp, fill=fg, font=font_obj, anchor=t_anc)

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

    def _on_mousewheel(self, event):
        if len(self._rows) * self._row_height > self._body_canvas.winfo_height():
            self._body_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            self._draw_body()

    def set_rows(self, rows_data):
        self._rows = [{"values": tuple(vals), "tag": tag} for vals, tag in rows_data]
        self._selected.clear()
        self._hover_idx = None
        self._last_clicked = None
        self._highlight_idx = None
        self._body_canvas.yview_moveto(0)
        self._on_resize()

    def bind_double_click(self, callback):
        self._double_click_cb = callback

    def selected_values(self):
        return [self._rows[i]["values"] for i in sorted(self._selected) if 0 <= i < len(self._rows)]

    def row_count(self):
        return len(self._rows)

    def highlight_first(self):
        if self._rows:
            self._highlight_idx = 0
            self._draw_body()

    def restore_first(self):
        if self._highlight_idx is not None:
            self._highlight_idx = None
            self._draw_body()


class AplikasiKeuangan(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KeuanganKu | Ringkasan Keuangan Pribadi")
        self.geometry("1140x790")
        self.minsize(920, 660)
        self.configure(bg=BG)
        self.conn = koneksi()
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS anggaran ("
            "bulan TEXT NOT NULL, kategori TEXT NOT NULL, jumlah INTEGER NOT NULL, "
            "PRIMARY KEY (bulan, kategori))"
        )
        self.conn.commit()
        self.semua_data = []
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
        style.configure("Vertical.TScrollbar", background=SOFT, troughcolor=SURFACE,
                        bordercolor=SURFACE, arrowsize=12)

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
        logo = TombolBulat(brand_row, "▣", command=self.muat_data,
                           bg=PRIMARY, fg="#FFFFFF", radius=10, padx=9, pady=4,
                           font=("Segoe UI", 11, "bold"))
        logo.pack(side="left", padx=(0, 10))
        tk.Label(brand_row, text=f"KeuanganKu  ·  {date.today().strftime('%B %Y').upper()}",
                 bg=BG, fg=TEAL, font=("Segoe UI", 8, "bold")).pack(side="left")

        tk.Label(kiri, text="Ruang kendali keuangan", bg=BG, fg=INK,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(kiri, text="Ringkasan analisis arus kas, pencatatan transaksi, dan riwayat keuanganmu.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

        kanan = tk.Frame(row, bg=BG)
        kanan.pack(side="right", anchor="s", pady=(10, 0))
        self.tombol(kanan, "◎  Anggaran", self._buka_anggaran,
                    SURFACE, PRIMARY, border=BORDER, radius=11, padx=13, pady=8).pack(side="left", padx=(0, 8))
        self.tombol(kanan, f"▦  {date.today().strftime('%d %b %Y')}",
                    lambda: self._set_status("Tanggal transaksi dapat diatur pada kolom tanggal."),
                    SURFACE, INK, border=BORDER, radius=11, padx=13, pady=8).pack(side="left", padx=(0, 8))
        self.tombol(kanan, "＋  Tambah transaksi", self._fokus_form,
                    PRIMARY, "#FFFFFF", radius=11, padx=14, pady=8).pack(side="left")

    def _buat_kartu_ringkasan(self):
        self.var_masuk = tk.StringVar(value="Rp 0")
        self.var_keluar = tk.StringVar(value="Rp 0")
        self.var_saldo = tk.StringVar(value="Rp 0")
        self.var_masuk_count = tk.StringVar(value="0 transaksi")
        self.var_keluar_count = tk.StringVar(value="0 transaksi")
        self.var_analisis = tk.StringVar(value="Belum ada arus kas")

        cards = [
            ("TOTAL PEMASUKAN", self.var_masuk, self.var_masuk_count, TEAL, "↗", SURFACE, BORDER, GREEN_SOFT),
            ("TOTAL PENGELUARAN", self.var_keluar, self.var_keluar_count, EXPENSE, "↘", SURFACE, BORDER, RED_SOFT),
            ("SALDO BERSIH", self.var_saldo, self.var_analisis, "#FFFFFF", "▣", PRIMARY, NAVY, TEAL),
        ]
        self.cards = []
        for i, (title, value, badge_var, color, icon, fill, border, badge_bg) in enumerate(cards):
            card = KartuBulat(self.grid_utama, fill=fill, border=border, radius=16,
                              border_width=1, padx=18, pady=15, fit_height=True, bg_outer=BG)
            card.grid(row=0, column=i, sticky="nsew",
                      padx=(0, 14 if i < 2 else 0), pady=(0, 14))
            inner = card.inner
            top = tk.Frame(inner, bg=fill)
            top.pack(fill="x")
            tk.Label(top, text=title, bg=fill,
                     fg="#D7E4EE" if i == 2 else MUTED,
                     font=("Segoe UI", 8, "bold")).pack(side="left")

            icon_pill = KartuBulat(top, fill=badge_bg, border=badge_bg, radius=8,
                                   border_width=0, padx=7, pady=2,
                                   fit_height=True, fit_width=True, bg_outer=fill)
            icon_pill.pack(side="right")
            tk.Label(icon_pill.inner, text=icon, bg=badge_bg, fg=color,
                     font=("Segoe UI", 11, "bold")).pack()

            tk.Label(inner, textvariable=value, bg=fill, fg=color,
                     font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(10, 8))

            sub_pill = KartuBulat(inner, fill=badge_bg, border=badge_bg, radius=8,
                                  border_width=0, padx=9, pady=3,
                                  fit_height=True, fit_width=True, bg_outer=fill)
            sub_pill.pack(anchor="w")
            tk.Label(sub_pill.inner, textvariable=badge_var, bg=badge_bg,
                     fg="#F1F6FA" if i == 2 else color,
                     font=("Segoe UI", 8, "bold")).pack()

            if i == 2:
                self._hiasan_gelombang(inner)
            self.cards.append(card)
            self._pasang_efek_kartu(card, is_hero=(i == 2))

    @staticmethod
    def _hiasan_gelombang(parent):
        canvas = tk.Canvas(parent, width=68, height=24, bg=PRIMARY,
                           highlightthickness=0, bd=0)
        canvas.place(relx=1.0, rely=1.0, anchor="se", x=-2, y=-2)
        canvas.create_line(2, 18, 12, 12, 22, 15, 33, 7, 45, 11, 56, 5, 66, 8,
                           fill=SLATE, width=2, smooth=True)

    @staticmethod
    def _pasang_efek_kartu(card, is_hero=False):
        normal = NAVY if is_hero else BORDER
        hover = SLATE if is_hero else CYAN
        card.bind("<Enter>", lambda _e, w=card, h=hover: w.set_border(h, 2))
        card.bind("<Leave>", lambda _e, w=card, n=normal: w.set_border(n, 1))

    def _buat_konten(self):
        self.panel_form = KartuBulat(self.grid_utama, fill=SURFACE, border=BORDER,
                                     radius=16, border_width=1, padx=18, pady=16, bg_outer=BG)
        self.panel_form.grid(row=1, column=0, sticky="nsew", padx=(0, 14))
        self._buat_form()

        self.panel_riwayat = KartuBulat(self.grid_utama, fill=SURFACE, border=BORDER,
                                        radius=16, border_width=1, padx=18, pady=16, bg_outer=BG)
        self.panel_riwayat.grid(row=1, column=1, columnspan=2, sticky="nsew")
        self._buat_riwayat()

    def _buat_form(self):
        panel = self.panel_form.inner
        tk.Label(panel, text="Tambah transaksi", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 2))
        tk.Label(panel, text="Isi detail transaksi barumu", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 13))

        seg_wrap = KartuBulat(panel, fill=PALE, border=PALE, radius=11,
                              border_width=0, padx=4, pady=4, fit_height=True, bg_outer=SURFACE)
        seg_wrap.pack(fill="x", pady=(0, 14))
        seg = seg_wrap.inner
        seg.columnconfigure(0, weight=1, uniform="seg")
        seg.columnconfigure(1, weight=1, uniform="seg")

        self.var_jenis = tk.StringVar(value="pengeluaran")
        self.type_buttons = {}
        for idx, (jenis, label) in enumerate((("pemasukan", "Pemasukan"), ("pengeluaran", "Pengeluaran"))):
            b = TombolBulat(seg, label, command=lambda j=jenis: self._pilih_jenis(j),
                            bg=PALE, fg=MUTED, radius=8, padx=6, pady=7,
                            font=("Segoe UI", 8, "bold"), expand=True)
            b.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 4, 0))
            self.type_buttons[jenis] = b
        self._pilih_jenis("pengeluaran")

        self.var_kategori = tk.StringVar()
        self.var_jumlah = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=str(date.today()))
        self.var_catatan = tk.StringVar()

        self.entry_kategori = self._buat_field(panel, "Kategori", "mis. makan, transport", self.var_kategori)
        grid = tk.Frame(panel, bg=SURFACE)
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="fgrid")
        grid.columnconfigure(1, weight=1, uniform="fgrid")
        self.entry_jumlah = self._buat_field(grid, "Jumlah (Rp)", "Rp 0", self.var_jumlah, 0, 0)
        self.entry_tanggal = self._buat_field(grid, "Tanggal", "YYYY-MM-DD", self.var_tanggal, 0, 1)
        self.entry_catatan = self._buat_field(panel, "Catatan (opsional)", "Tambahkan catatan...", self.var_catatan)

        tk.Frame(panel, bg=SURFACE).pack(fill="both", expand=True)
        self.submit_button = TombolBulat(panel, "＋  Tambah transaksi", self.tambah,
                                         bg=PRIMARY, fg="#FFFFFF", radius=11,
                                         padx=12, pady=11, expand=True)
        self.submit_button.pack(fill="x", pady=(8, 4))
        tk.Label(panel, text="Tekan Ctrl + Enter untuk menyimpan cepat", bg=SURFACE,
                 fg=SLATE, font=("Segoe UI", 8)).pack(pady=(2, 0))
        panel.bind_all("<Control-Return>", self._enter_tambah)

    def _buat_field(self, parent, label, placeholder, variable, row=None, column=None):
        cell = tk.Frame(parent, bg=SURFACE)
        if row is None:
            cell.pack(fill="x", pady=(0, 10))
        else:
            cell.grid(row=row, column=column, sticky="ew",
                      padx=(0 if column == 0 else 8, 0), pady=(0, 10))
        tk.Label(cell, text=label, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 4))

        box = KartuBulat(cell, fill=SURFACE, border=BORDER, radius=10,
                         border_width=1, padx=10, pady=7, fit_height=True, bg_outer=SURFACE)
        box.pack(fill="x")
        entry = tk.Entry(box.inner, textvariable=variable, bg=SURFACE, fg=INK,
                         insertbackground=PRIMARY, relief="flat", bd=0,
                         highlightthickness=0, font=("Segoe UI", 9))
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

    def _pilih_jenis(self, jenis):
        self.var_jenis.set(jenis)
        for key, button in self.type_buttons.items():
            aktif = key == jenis
            button.set_colors(PRIMARY if aktif else PALE, "#FFFFFF" if aktif else MUTED)

    def _buat_riwayat(self):
        panel = self.panel_riwayat.inner
        top = tk.Frame(panel, bg=SURFACE)
        top.pack(fill="x", pady=(0, 10))

        title_area = tk.Frame(top, bg=SURFACE)
        title_area.pack(side="left", fill="x", expand=True)
        title_line = tk.Frame(title_area, bg=SURFACE)
        title_line.pack(anchor="w")
        tk.Label(title_line, text="Riwayat transaksi", bg=SURFACE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        self.status_wrap = KartuBulat(title_line, fill=GREEN_SOFT, border=GREEN_SOFT, radius=8,
                                      border_width=0, padx=8, pady=2,
                                      fit_height=True, fit_width=True, bg_outer=SURFACE)
        self.status_wrap.pack(side="left", padx=(9, 0))
        self.status_label = tk.Label(self.status_wrap.inner, text="● Siap", bg=GREEN_SOFT, fg=TEAL,
                                     font=("Segoe UI", 8, "bold"))
        self.status_label.pack()

        tk.Label(title_area, text="Klik dua kali baris untuk melihat detail transaksi.",
                 bg=SURFACE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 0))

        actions = tk.Frame(top, bg=SURFACE)
        actions.pack(side="right", anchor="n")
        self.tombol(actions, "▣  Hapus terpilih", self.hapus, RED_SOFT, EXPENSE,
                    border="#F2C8C0", radius=10, padx=10, pady=7).pack(side="left", padx=(0, 7))
        self.tombol(actions, "↓  Ekspor Excel", self.ekspor, PALE, PRIMARY,
                    border=BORDER, radius=10, padx=10, pady=7).pack(side="left")

        search_box = KartuBulat(panel, fill=SURFACE, border=BORDER, radius=10,
                                border_width=1, padx=10, pady=7, fit_height=True, bg_outer=SURFACE)
        search_box.pack(fill="x", pady=(0, 10))
        search_row = search_box.inner
        tk.Label(search_row, text="⌕", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 11)).pack(side="left", padx=(0, 6))
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_: self._render_tabel())
        search = tk.Entry(search_row, textvariable=self.var_cari, bg=SURFACE, fg=SLATE,
                          insertbackground=PRIMARY, relief="flat", bd=0,
                          highlightthickness=0, font=("Segoe UI", 9))
        search.pack(side="left", fill="x", expand=True)
        search._placeholder = "Cari kategori atau catatan..."
        search._box = search_box
        search.insert(0, search._placeholder)
        search.bind("<FocusIn>", lambda _e: self._hapus_placeholder(search))
        search.bind("<FocusOut>", lambda _e: self._pasang_placeholder(search))

        table_wrap = KartuBulat(panel, fill=SURFACE, border=BORDER, radius=12,
                                border_width=1, padx=7, pady=7, bg_outer=SURFACE)
        table_wrap.pack(fill="both", expand=True)
        cols = [
            ("No", "NO", 46, 0, "center"),
            ("id", "ID", 48, 0, "center"),
            ("tanggal", "TANGGAL", 96, 0, "center"),
            ("jenis", "JENIS", 96, 0, "center"),
            ("kategori", "KATEGORI", 82, 1, "w"),
            ("jumlah", "JUMLAH", 118, 0, "e"),
            ("catatan", "CATATAN", 96, 2, "w"),
        ]
        self.tabel = TabelCanvas(table_wrap.inner, cols)
        self.tabel.pack(fill="both", expand=True)
        self.tabel.bind_double_click(self._detail_transaksi)

        self.footer_count = tk.StringVar(value="Menampilkan 0 transaksi")
        tk.Label(panel, textvariable=self.footer_count, bg=SURFACE,
                 fg=MUTED, anchor="w", font=("Segoe UI", 8),
                 pady=4).pack(fill="x", side="bottom", pady=(6, 0))

    def tombol(self, parent, text, command, bg, fg, border=None, radius=10, padx=13, pady=8):
        return TombolBulat(parent, text, command=command, bg=bg, fg=fg,
                           border=border, radius=radius, padx=padx, pady=pady)

    def _render_tabel(self):
        if not hasattr(self, "tabel"):
            return
        query = self.var_cari.get().strip().lower()
        if query == "cari kategori atau catatan...":
            query = ""
        shown = [r for r in self.semua_data
                 if not query or query in str(r[3]).lower() or query in str(r[5] or "").lower()]
        rows_data = [
            ((no, r[0], r[1], r[2].capitalize(), r[3], rupiah(r[4]), r[5] or "-"), r[2])
            for no, r in enumerate(shown, 1)
        ]
        self.tabel.set_rows(rows_data)
        self.footer_count.set(f"Menampilkan {len(shown)} dari {len(self.semua_data)} transaksi")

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
        self.var_masuk_count.set(f"{sum(1 for r in self.semua_data if r[2] == 'pemasukan')} transaksi")
        self.var_keluar_count.set(f"{sum(1 for r in self.semua_data if r[2] == 'pengeluaran')} transaksi")

        if masuk == 0 and keluar == 0:
            self.var_analisis.set("Belum ada transaksi")
        elif masuk > 0:
            rasio = round((saldo / masuk) * 100)
            status = "Surplus · Hemat" if saldo >= 0 else "Defisit"
            self.var_analisis.set(f"{status} {abs(rasio)}%")
        else:
            self.var_analisis.set("Defisit · Tanpa pemasukan")
        self._render_tabel()

    @staticmethod
    def _nilai_bersih(var, placeholder):
        val = var.get().strip()
        return "" if val == placeholder else val

    def tambah(self):
        raw_amount = self._nilai_bersih(self.var_jumlah, "Rp 0").replace(".", "").replace(",", "")
        try:
            jumlah = int(raw_amount)
            if jumlah <= 0:
                raise ValueError
        except ValueError:
            self._set_status("Jumlah harus angka lebih dari nol", error=True)
            messagebox.showerror("Jumlah belum valid", "Masukkan nominal berupa angka lebih dari 0.")
            self.var_jumlah.set("")
            return
        tanggal = self._nilai_bersih(self.var_tanggal, "YYYY-MM-DD") or str(date.today())
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError:
            self._set_status("Format tanggal perlu diperiksa", error=True)
            messagebox.showerror("Tanggal tidak valid", "Gunakan format YYYY-MM-DD, misalnya 2026-12-01.")
            return
        kategori = self._nilai_bersih(self.var_kategori, "mis. makan, transport") or "lainnya"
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
        self._set_status(f"Transaksi {self.var_jenis.get()} berhasil disimpan")
        if self.tabel.row_count():
            self.tabel.highlight_first()
            self.after(1200, self.tabel.restore_first)

    def hapus(self):
        selected = self.tabel.selected_values()
        if not selected:
            self._set_status("Pilih transaksi pada tabel terlebih dahulu", error=True)
            messagebox.showwarning("Belum ada pilihan", "Pilih satu atau beberapa transaksi pada tabel.")
            return
        if not messagebox.askyesno("Konfirmasi hapus", f"Hapus {len(selected)} transaksi terpilih?"):
            return
        for vals in selected:
            self.conn.execute("DELETE FROM transaksi WHERE id=?", (vals[1],))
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

    def _detail_transaksi(self):
        selected = self.tabel.selected_values()
        if not selected:
            return
        vals = selected[0]
        messagebox.showinfo(
            "Detail transaksi",
            f"Tanggal: {vals[2]}\nJenis: {vals[3]}\nKategori: {vals[4]}\nJumlah: {vals[5]}\nCatatan: {vals[6]}"
        )

    def _set_status(self, text, error=False):
        bg = RED_SOFT if error else GREEN_SOFT
        fg = EXPENSE if error else TEAL
        self.status_wrap.set_fill(bg)
        self.status_label.configure(text=f"● {text}", bg=bg, fg=fg)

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
                 bg=PRIMARY, fg="#D7E4EE", font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 16))

        content = tk.Frame(win, bg=BG)
        content.pack(fill="both", expand=True, padx=18, pady=16)

        form = KartuBulat(content, fill=SURFACE, border=BORDER, radius=14,
                          border_width=1, padx=14, pady=12, fit_height=True, bg_outer=BG)
        form.pack(fill="x", pady=(0, 12))
        fields = form.inner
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

        def make_input(col, var, padx_cfg):
            b = KartuBulat(fields, fill=SURFACE, border=BORDER, radius=9,
                           border_width=1, padx=9, pady=6, fit_height=True, bg_outer=SURFACE)
            b.grid(row=1, column=col, sticky="ew", padx=padx_cfg)
            e = tk.Entry(b.inner, textvariable=var, bg=SURFACE, fg=INK,
                         insertbackground=PRIMARY, relief="flat", bd=0,
                         highlightthickness=0, font=("Segoe UI", 9))
            e.pack(fill="x")
            e.bind("<FocusIn>", lambda _ev, box=b: box.set_border(CYAN, 1.5))
            e.bind("<FocusOut>", lambda _ev, box=b: box.set_border(BORDER, 1))
            return e

        category_entry = make_input(0, category_var, 0)
        make_input(1, amount_var, 8)
        month_entry = make_input(2, month_var, (8, 0))

        table_frame = KartuBulat(content, fill=SURFACE, border=BORDER, radius=14,
                                 border_width=1, padx=7, pady=7, bg_outer=BG)
        table_frame.pack(fill="both", expand=True)
        cols = [
            ("kategori", "KATEGORI", 140, 1, "w"),
            ("batas", "BATAS ANGGARAN", 130, 0, "e"),
            ("terpakai", "TERPAKAI", 120, 0, "e"),
            ("sisa", "SISA", 120, 0, "e"),
            ("progres", "PEMAKAIAN", 105, 0, "center"),
        ]
        tree = TabelCanvas(table_frame.inner, cols, empty_text="Belum ada anggaran untuk bulan ini.")
        tree.pack(fill="both", expand=True)

        status = tk.Label(content, text="Klik dua kali anggaran untuk mengubahnya.",
                          bg=BG, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        status.pack(fill="x", pady=(7, 0))

        def refresh():
            month = month_var.get().strip()
            if len(month) != 7 or month[4:5] != "-":
                status.configure(text="Format bulan harus YYYY-MM, misalnya 2026-12.", fg=EXPENSE)
                return
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                status.configure(text="Bulan tidak valid. Gunakan format YYYY-MM.", fg=EXPENSE)
                return
            budgets = self.conn.execute(
                "SELECT kategori, jumlah FROM anggaran WHERE bulan=? ORDER BY kategori COLLATE NOCASE", (month,)
            ).fetchall()
            rows_data = []
            for category, limit in budgets:
                spent = self.conn.execute(
                    "SELECT COALESCE(SUM(jumlah),0) FROM transaksi "
                    "WHERE jenis='pengeluaran' AND LOWER(kategori)=LOWER(?) AND tanggal LIKE ?",
                    (category, month + "%")
                ).fetchone()[0]
                remaining = limit - spent
                percent = round(spent * 100 / limit) if limit else 0
                tag = "lebih" if spent > limit else "peringatan" if percent >= 80 else "aman"
                rows_data.append(((category, rupiah(limit), rupiah(spent), rupiah(remaining), f"{percent}%"), tag))
            tree.set_rows(rows_data)
            status.configure(
                text=f"Anggaran bulan {month} · {len(budgets)} kategori. Klik dua kali baris untuk mengubah.",
                fg=MUTED
            )

        def save_budget():
            category = category_var.get().strip()
            month = month_var.get().strip()
            try:
                datetime.strptime(month, "%Y-%m")
                amount = int(amount_var.get().strip().replace(".", "").replace(",", ""))
                if amount <= 0 or not category:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Data anggaran belum valid",
                    "Isi kategori, bulan dengan format YYYY-MM, dan batas anggaran lebih dari 0.",
                    parent=win
                )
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
            status.configure(text=f"Anggaran {category} tersimpan.", fg=TEAL)

        def load_selected():
            selection = tree.selected_values()
            if not selection:
                return
            category = selection[0][0]
            row = self.conn.execute("SELECT jumlah FROM anggaran WHERE bulan=? AND kategori=?",
                                    (month_var.get().strip(), category)).fetchone()
            if row:
                category_var.set(category)
                amount_var.set(str(row[0]))

        def delete_selected():
            selection = tree.selected_values()
            if not selection:
                messagebox.showwarning("Pilih anggaran", "Pilih anggaran yang ingin dihapus.", parent=win)
                return
            category = selection[0][0]
            if not messagebox.askyesno("Hapus anggaran", f"Hapus anggaran kategori {category}?", parent=win):
                return
            self.conn.execute("DELETE FROM anggaran WHERE bulan=? AND kategori=?",
                              (month_var.get().strip(), category))
            self.conn.commit()
            refresh()
            status.configure(text=f"Anggaran {category} dihapus.", fg=TEAL)

        tree.bind_double_click(load_selected)
        month_entry.bind("<Return>", lambda _e: refresh())
        controls = tk.Frame(content, bg=BG)
        controls.pack(fill="x", pady=(11, 0))
        self.tombol(controls, "Simpan / perbarui", save_budget, PRIMARY, "#FFFFFF", radius=10).pack(side="left")
        self.tombol(controls, "Hapus pilihan", delete_selected, RED_SOFT, EXPENSE,
                    border="#F2C8C0", radius=10).pack(side="left", padx=8)
        self.tombol(controls, "Tutup", win.destroy, SURFACE, INK, border=BORDER, radius=10).pack(side="right")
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