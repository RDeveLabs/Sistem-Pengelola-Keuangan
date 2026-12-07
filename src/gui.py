"""GUI CustomTkinter: tampilan bersih tanpa kotak container, sudut membulat."""
import calendar
import sys
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageDraw

from src import layanan
from src.eksport_excel import ekspor_excel
from src.utils import rupiah

BG, INK, MUTED, BLUE = "#FFFFFF", "#21295C", "#6B7C93", "#1B3B6F"
SOFT, RED, GREEN = "#EEF3F8", "#C85A48", "#1C7293"
GARIS = "#D5DEE8"
BLN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
# periode: (kunci pengelompokan dari tanggal, jumlah batang terakhir)
PERIODE = {
    "Harian": (lambda t: t, 14),
    "Bulanan": (lambda t: t[:7], 12),
    "6 Bulanan": (lambda t: f"{t[:4]}-S{1 if int(t[5:7]) <= 6 else 2}", 6),
    "Tahunan": (lambda t: t[:4], 6),
}
ASET = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "assets"


def F(ukuran=13, tebal=False):
    return ctk.CTkFont("Poppins", ukuran, "bold" if tebal else "normal")


def label(induk, teks="", ukuran=13, warna=INK, tebal=False, **kw):
    return ctk.CTkLabel(induk, text=teks, font=F(ukuran, tebal), text_color=warna, **kw)


def tombol(induk, teks, aksi, utama=False, **kw):
    return ctk.CTkButton(induk, text=teks, command=aksi, font=F(12, True), corner_radius=18, height=36,
                         fg_color=BLUE if utama else SOFT, text_color="white" if utama else INK,
                         hover_color=INK if utama else "#DCE7F1", **kw)


def isian(induk, petunjuk, **kw):
    return ctk.CTkEntry(induk, placeholder_text=petunjuk, font=F(), corner_radius=18, height=38,
                        border_width=0, fg_color=SOFT, text_color=INK, **kw)


def pilihan(induk, nilai, aksi):
    return ctk.CTkSegmentedButton(induk, values=nilai, command=aksi, font=F(12, True), corner_radius=18,
                                  height=36, fg_color=SOFT, unselected_color=SOFT, text_color=INK,
                                  selected_color="#C9DCEE", selected_hover_color="#C9DCEE",
                                  unselected_hover_color="#DCE7F1")


def garis(induk, tegak=False):
    return tk.Frame(induk, bg=GARIS, width=1 if tegak else 10, height=10 if tegak else 1)


def ikon_cari():
    g = Image.new("RGBA", (64, 64))
    d = ImageDraw.Draw(g)
    d.ellipse((8, 8, 42, 42), outline=MUTED, width=6)
    d.line((38, 38, 55, 55), fill=MUTED, width=7)
    return ctk.CTkImage(g, size=(16, 16))


def nama_periode(k, mode):
    if mode == "Harian":
        return f"{k[8:10]}/{k[5:7]}"
    if mode == "Bulanan":
        return f"{BLN[int(k[5:7]) - 1]} {k[2:4]}"
    return f"{k[5:]} {k[:4]}" if mode == "6 Bulanan" else k


class Aplikasi(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode("light")
        super().__init__(fg_color=BG)
        for berkas in ("Poppins-Regular.ttf", "Poppins-Bold.ttf"):
            ctk.FontManager.load_font(str(ASET / "fonts" / berkas))
        self.title("Keuangan Pribadi")
        self.geometry("1100x700")
        self.minsize(960, 620)
        self.conn = layanan.buka()
        self.terpilih = set()
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=1)

        atas = ctk.CTkFrame(self, fg_color=BG)
        atas.grid(row=0, column=0, columnspan=3, sticky="ew", padx=28, pady=(20, 8))
        label(atas, "Keuangan Pribadi", 22, tebal=True).pack(side="left")
        self.menu = pilihan(atas, ["Transaksi", "Analisis", "Anggaran"], self.buka_halaman)
        self.menu.pack(side="right")

        ringkas = ctk.CTkFrame(self, fg_color=BG)
        ringkas.grid(row=1, column=0, columnspan=3, sticky="ew", padx=28, pady=8)
        self.angka = []
        for i, (judul, warna) in enumerate((("Saldo", INK), ("Pemasukan", GREEN), ("Pengeluaran", RED))):
            ringkas.grid_columnconfigure(i, weight=1)
            label(ringkas, judul, 12, MUTED).grid(row=0, column=i, sticky="w")
            self.angka.append(label(ringkas, "", 26, warna, True))
            self.angka[-1].grid(row=1, column=i, sticky="w")
        self.status = label(ringkas, "", 12, MUTED)
        self.status.grid(row=2, column=0, columnspan=3, sticky="w")

        garis(self).grid(row=2, column=0, columnspan=3, sticky="ew", padx=28, pady=4)
        garis(self, True).grid(row=3, column=1, sticky="ns", padx=(0, 20), pady=(8, 20))
        self.buat_form()
        self.halaman = {n: ctk.CTkFrame(self, fg_color=BG) for n in ("Transaksi", "Analisis", "Anggaran")}
        self.buat_riwayat(self.halaman["Transaksi"])
        self.periode = pilihan(self.halaman["Analisis"], list(PERIODE), lambda _: self.gambar())
        self.periode.set("Bulanan")
        self.periode.pack(anchor="w", pady=(0, 10))
        self.kanvas = tk.Canvas(self.halaman["Analisis"], bg=BG, highlightthickness=0)
        self.kanvas.pack(fill="both", expand=True)
        self.kanvas.bind("<Configure>", lambda e: self.gambar())
        self.buat_anggaran(self.halaman["Anggaran"])
        self.menu.set("Transaksi")
        self.buka_halaman("Transaksi")
        self.muat()

    def buka_halaman(self, nama):
        for h in self.halaman.values():
            h.grid_forget()
        self.halaman[nama].grid(row=3, column=2, sticky="nsew", padx=(0, 28), pady=(8, 20))

    def buat_form(self):
        f = ctk.CTkFrame(self, fg_color=BG, width=260)
        f.grid(row=3, column=0, sticky="n", padx=28, pady=8)
        label(f, "Transaksi baru", 15, tebal=True).pack(anchor="w", pady=(0, 8))
        self.jenis = pilihan(f, ["Pemasukan", "Pengeluaran"], None)
        self.jenis.set("Pengeluaran")
        self.jenis.pack(fill="x", pady=5)
        self.jumlah, self.kategori, self.catatan = (
            isian(f, p, width=260) for p in ("Jumlah (Rp)", "Kategori", "Catatan (opsional)"))
        for e in (self.jumlah, self.kategori, self.catatan):
            e.pack(pady=5)
            e.bind("<Return>", lambda _: self.simpan())
        self.tanggal = tombol(f, str(date.today()), self.kalender)
        self.tanggal.pack(fill="x", pady=5)
        tombol(f, "Simpan", self.simpan, True).pack(fill="x", pady=(12, 0))

    def kalender(self):
        win = ctk.CTkToplevel(self, fg_color=BG)
        win.title("Pilih tanggal")
        win.resizable(False, False)
        win.transient(self)
        th, bl = map(int, self.tanggal.cget("text").split("-")[:2])

        def pilih(hari):
            self.tanggal.configure(text=f"{th}-{bl:02d}-{hari:02d}")
            win.destroy()

        def isi(geser=0):
            nonlocal th, bl
            th, bl = divmod(th * 12 + bl - 1 + geser, 12)
            bl += 1
            for w in win.winfo_children():
                w.destroy()
            tombol(win, "‹", lambda: isi(-1), width=36).grid(row=0, column=0, padx=3, pady=8)
            label(win, f"{bl:02d} / {th}", tebal=True).grid(row=0, column=1, columnspan=5)
            tombol(win, "›", lambda: isi(1), width=36).grid(row=0, column=6, padx=3)
            for k, h in enumerate("Sn Sl Rb Km Jm Sb Mg".split()):
                label(win, h, 11, MUTED).grid(row=1, column=k)
            for b, minggu in enumerate(calendar.monthcalendar(th, bl), 2):
                for k, hari in enumerate(minggu):
                    if hari:
                        tombol(win, str(hari), lambda d=hari: pilih(d), width=36).grid(
                            row=b, column=k, padx=3, pady=3)

        isi()
        win.after(100, win.grab_set)

    def buat_riwayat(self, h):
        bar = ctk.CTkFrame(h, fg_color=BG)
        bar.pack(fill="x")
        kotak = ctk.CTkFrame(bar, fg_color=SOFT, corner_radius=19)
        kotak.pack(side="left")
        label(kotak, "", image=ikon_cari()).pack(side="left", padx=(14, 0))
        self.cari = isian(kotak, "Cari kategori atau catatan...", width=230)
        self.cari.pack(side="left", padx=(0, 8))
        self.cari.bind("<KeyRelease>", lambda _: self.tampil())
        tombol(bar, "Ekspor Excel", self.ekspor, width=110).pack(side="right")
        tombol(bar, "Hapus", self.hapus, width=80).pack(side="right", padx=8)
        kepala = ctk.CTkFrame(h, fg_color=SOFT, corner_radius=14)
        kepala.pack(fill="x", pady=(14, 4), padx=(0, 22))
        self.kolom(kepala)
        for k, (teks, rata) in enumerate((("Tanggal", "w"), ("Kategori", "w"), ("Catatan", "w"), ("Jumlah", "e"))):
            label(kepala, teks, 12, MUTED, True, anchor=rata).grid(row=0, column=k, padx=12, pady=5, sticky="ew")
        self.daftar = ctk.CTkScrollableFrame(h, fg_color=BG)
        self.daftar.pack(fill="both", expand=True)
        self.info = label(h, "", 11, MUTED)
        self.info.pack(anchor="w")

    def kolom(self, induk):
        for k, lebar in enumerate((110, 140, 180, 140)):
            induk.grid_columnconfigure(k, minsize=lebar, weight=1 if k == 2 else 0)

    def tampil(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        q = self.cari.get().strip().lower()
        cocok = [r for r in self.data if q in f"{r[3]} {r[5] or ''}".lower()]
        for r in cocok[:100]:
            idt, tgl, jenis, kat, jml, cat = r
            baris = ctk.CTkFrame(self.daftar, corner_radius=16,
                                 fg_color="#DCE9F5" if idt in self.terpilih else BG)
            baris.pack(fill="x", pady=2)
            self.kolom(baris)
            sel = [label(baris, tgl, 12, MUTED), label(baris, kat[:16]), label(baris, (cat or "-")[:28], 12, MUTED),
                   label(baris, ("+ " if jenis == "pemasukan" else "- ") + rupiah(jml), 13,
                         GREEN if jenis == "pemasukan" else RED, True)]
            for k, s in enumerate(sel):
                s.grid(row=0, column=k, padx=12, pady=6, sticky="e" if k == 3 else "w")
            garis(self.daftar).pack(fill="x", padx=12)
            for w in (baris, *sel):
                w.bind("<Button-1>", lambda e, i=idt, b=baris: self.klik(i, b))
                w.bind("<Double-Button-1>", lambda e, x=r: messagebox.showinfo(
                    "Detail transaksi", f"Tanggal: {x[1]}\nJenis: {x[2]}\nKategori: {x[3]}\n"
                    f"Jumlah: {rupiah(x[4])}\nCatatan: {x[5] or '-'}"))
        self.info.configure(text=f"Menampilkan {len(cocok[:100])} dari {len(self.data)} transaksi. "
                                 "Klik untuk memilih, klik dua kali untuk detail.")

    def klik(self, idt, baris):
        self.terpilih ^= {idt}
        baris.configure(fg_color="#DCE9F5" if idt in self.terpilih else BG)

    def muat(self):
        self.data = layanan.semua(self.conn)
        masuk = sum(r[4] for r in self.data if r[2] == "pemasukan")
        keluar = sum(r[4] for r in self.data if r[2] == "pengeluaran")
        for w, n in zip(self.angka, (masuk - keluar, masuk, keluar)):
            w.configure(text=rupiah(n))
        teks = "Belum ada transaksi"
        if self.data:
            teks = "Surplus" if masuk >= keluar else "Defisit"
            if masuk:
                teks += f" {abs(round((masuk - keluar) * 100 / masuk))}% dari pemasukan"
        self.status.configure(text=teks)
        self.tampil()
        self.gambar()
        self.muat_anggaran()

    def simpan(self):
        try:
            layanan.tambah(self.conn, self.tanggal.cget("text"), self.jenis.get().lower(),
                           self.kategori.get(), self.jumlah.get(), self.catatan.get())
        except ValueError:
            return messagebox.showerror("Belum valid", "Isi jumlah dengan angka lebih dari 0.")
        for e in (self.jumlah, self.kategori, self.catatan):
            e.delete(0, "end")
        self.muat()

    def hapus(self):
        if not self.terpilih:
            return messagebox.showwarning("Belum ada pilihan", "Klik transaksi yang akan dihapus.")
        if messagebox.askyesno("Konfirmasi", f"Hapus {len(self.terpilih)} transaksi terpilih?"):
            layanan.hapus(self.conn, self.terpilih)
            self.terpilih.clear()
            self.muat()

    def ekspor(self):
        nama = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile="laporan_keuangan.xlsx",
                                            filetypes=[("Excel", "*.xlsx")])
        if nama:
            try:
                messagebox.showinfo("Berhasil", f"Tersimpan: {ekspor_excel(self.conn, nama)}")
            except OSError as e:
                messagebox.showerror("Ekspor gagal", str(e))

    def gambar(self):
        c = self.kanvas
        c.delete("all")
        lebar, tinggi = c.winfo_width(), c.winfo_height()
        mode = self.periode.get()
        kunci, batas = PERIODE[mode]
        bulan = sorted({kunci(r[1]) for r in self.data})[-batas:]
        c.create_text(0, 10, anchor="w", fill=INK, font=("Poppins", 12, "bold"),
                      text=f"Tren {mode.lower()} (biru: masuk, merah: keluar)" if bulan else "Belum ada data")
        if not bulan:
            return
        nilai = [[sum(r[4] for r in self.data if kunci(r[1]) == b and r[2] == j)
                  for j in ("pemasukan", "pengeluaran")] for b in bulan]
        puncak, dasar = max(max(v) for v in nilai), tinggi * 0.55
        for i, (b, v) in enumerate(zip(bulan, nilai)):
            x = (i + 0.5) * lebar / len(bulan)
            for dx, n, warna in zip((-9, 9), v, (GREEN, RED)):
                if n:
                    c.create_line(x + dx, dasar, x + dx, dasar - n / puncak * (dasar - 50),
                                  width=14, capstyle="round", fill=warna)
            c.create_text(x, dasar + 24, text=nama_periode(b, mode), fill=MUTED, font=("Poppins", 8))
        per = {}
        for r in self.data:
            if r[2] == "pengeluaran" and kunci(r[1]) in bulan:
                per[r[3]] = per.get(r[3], 0) + r[4]
        c.create_line(0, dasar + 45, lebar, dasar + 45, fill=GARIS)
        y = dasar + 70
        for kat, n in sorted(per.items(), key=lambda x: -x[1])[:4]:
            c.create_text(0, y, anchor="w", text=kat[:18], fill=INK)
            c.create_line(150, y, 150 + n / max(per.values()) * max(lebar - 320, 40), y,
                          width=12, capstyle="round", fill=BLUE)
            c.create_text(lebar, y, anchor="e", text=rupiah(n), fill=MUTED)
            y += 28

    def buat_anggaran(self, h):
        bar = ctk.CTkFrame(h, fg_color=BG)
        bar.pack(fill="x")
        self.ang = [isian(bar, p, width=130) for p in ("YYYY-MM", "Kategori", "Batas (Rp)")]
        self.ang[0].insert(0, date.today().strftime("%Y-%m"))
        for e in self.ang:
            e.pack(side="left", padx=(0, 8))
        self.ang[0].bind("<KeyRelease>", lambda _: self.muat_anggaran())
        tombol(bar, "Simpan", self.simpan_anggaran, True, width=90).pack(side="left")
        self.list_ang = ctk.CTkScrollableFrame(h, fg_color=BG)
        self.list_ang.pack(fill="both", expand=True, pady=10)

    def muat_anggaran(self):
        for w in self.list_ang.winfo_children():
            w.destroy()
        bulan = self.ang[0].get()
        for kat, batas, pakai in layanan.anggaran(self.conn, bulan):
            baris = ctk.CTkFrame(self.list_ang, fg_color=BG)
            baris.pack(fill="x", pady=6)
            tombol(baris, "Hapus", lambda k=kat: self.buang_anggaran(bulan, k), width=70).pack(side="right")
            label(baris, f"{kat}: {rupiah(pakai)} / {rupiah(batas)}  (sisa {rupiah(batas - pakai)})").pack(anchor="w")
            p = ctk.CTkProgressBar(baris, height=10, corner_radius=5, fg_color=SOFT,
                                   progress_color=RED if pakai >= batas * 0.8 else GREEN)
            p.set(min(pakai / batas, 1))
            p.pack(fill="x", padx=(0, 12))

    def simpan_anggaran(self):
        try:
            layanan.simpan_anggaran(self.conn, *(e.get() for e in self.ang))
        except ValueError:
            return messagebox.showerror("Belum valid", "Isi bulan (YYYY-MM), kategori, dan batas > 0.")
        for e in self.ang[1:]:
            e.delete(0, "end")
        self.muat_anggaran()

    def buang_anggaran(self, bulan, kategori):
        if messagebox.askyesno("Konfirmasi", f"Hapus anggaran {kategori}?"):
            with self.conn:
                layanan.hapus_anggaran(self.conn, bulan, kategori)
            self.muat_anggaran()


def jalankan_gui():
    app = Aplikasi()
    app.mainloop()
    app.conn.close()


if __name__ == "__main__":
    jalankan_gui()
