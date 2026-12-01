"""
Modul GUI (Tkinter) - Dikerjakan oleh Anggota 3
Tugas: tampilan grafis aplikasi (form input, tabel riwayat, ringkasan, tombol ekspor).
Jalankan dengan:  python gui.py
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from database import koneksi
from utils import rupiah
from eksport_excel import ekspor_excel


class AplikasiKeuangan(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aplikasi Keuangan Pribadi")
        self.geometry("860x560")
        self.conn = koneksi()
        self.buat_form()
        self.buat_tabel()
        self.buat_ringkasan()
        self.muat_data()
        self.protocol("WM_DELETE_WINDOW", self.tutup)

    # ---------- Tampilan ----------
    def buat_form(self):
        form = ttk.LabelFrame(self, text="Tambah Transaksi", padding=10)
        form.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(form, text="Jenis").grid(row=0, column=0, sticky="w")
        self.var_jenis = tk.StringVar(value="pengeluaran")
        ttk.Combobox(form, textvariable=self.var_jenis, state="readonly",
                     values=("pemasukan", "pengeluaran"), width=14).grid(row=1, column=0, padx=4)

        ttk.Label(form, text="Kategori").grid(row=0, column=1, sticky="w")
        self.var_kategori = tk.StringVar()
        ttk.Entry(form, textvariable=self.var_kategori, width=16).grid(row=1, column=1, padx=4)

        ttk.Label(form, text="Jumlah (Rp)").grid(row=0, column=2, sticky="w")
        self.var_jumlah = tk.StringVar()
        ttk.Entry(form, textvariable=self.var_jumlah, width=14).grid(row=1, column=2, padx=4)

        ttk.Label(form, text="Tanggal (YYYY-MM-DD)").grid(row=0, column=3, sticky="w")
        self.var_tanggal = tk.StringVar(value=str(date.today()))
        ttk.Entry(form, textvariable=self.var_tanggal, width=16).grid(row=1, column=3, padx=4)

        ttk.Label(form, text="Catatan").grid(row=0, column=4, sticky="w")
        self.var_catatan = tk.StringVar()
        ttk.Entry(form, textvariable=self.var_catatan, width=20).grid(row=1, column=4, padx=4)

        tombol = ttk.Frame(self)
        tombol.pack(fill="x", padx=10, pady=5)
        ttk.Button(tombol, text="Tambah", command=self.tambah).pack(side="left", padx=4)
        ttk.Button(tombol, text="Hapus Terpilih", command=self.hapus).pack(side="left", padx=4)
        ttk.Button(tombol, text="Ekspor ke Excel", command=self.ekspor).pack(side="left", padx=4)

    def buat_tabel(self):
        bingkai = ttk.Frame(self)
        bingkai.pack(fill="both", expand=True, padx=10, pady=5)
        kolom = ("No", "id", "tanggal", "jenis", "kategori", "jumlah", "catatan")
        self.tabel = ttk.Treeview(bingkai, columns=kolom, show="headings", height=14)
        for nama, lebar in zip(kolom, (50, 50, 100, 100, 120, 120, 260)):
            self.tabel.heading(nama, text=nama.capitalize())
            self.tabel.column(nama, width=lebar, anchor="w")
        gulir = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

    def buat_ringkasan(self):
        self.var_ringkasan = tk.StringVar()
        ttk.Label(self, textvariable=self.var_ringkasan,
                  font=("Arial", 11, "bold")).pack(pady=8)

    # ---------- Logika ----------
    def muat_data(self):
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        baris = self.conn.execute(
            "SELECT id, tanggal, jenis, kategori, jumlah, catatan "
            "FROM transaksi ORDER BY tanggal DESC, id DESC"
        ).fetchall()
        for nomor, r in enumerate(baris, start=1):
            self.tabel.insert("", "end", values=(nomor, r[0], r[1], r[2], r[3], rupiah(r[4]), r[5] or ""))
        masuk = sum(r[4] for r in baris if r[2] == "pemasukan")
        keluar = sum(r[4] for r in baris if r[2] == "pengeluaran")
        self.var_ringkasan.set(
            f"Pemasukan: {rupiah(masuk)}   |   Pengeluaran: {rupiah(keluar)}   |   "
            f"Saldo: {rupiah(masuk - keluar)}"
        )

    def tambah(self):
        try:
            jumlah = int(self.var_jumlah.get())
            if jumlah <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input salah", "Jumlah harus berupa angka lebih dari 0.")
            return
        kategori = self.var_kategori.get().strip() or "lainnya"
        tanggal = self.var_tanggal.get().strip() or str(date.today())
        self.conn.execute(
            "INSERT INTO transaksi (tanggal, jenis, kategori, jumlah, catatan) VALUES (?,?,?,?,?)",
            (tanggal, self.var_jenis.get(), kategori, jumlah, self.var_catatan.get().strip()),
        )
        self.conn.commit()
        self.var_kategori.set("")
        self.var_jumlah.set("")
        self.var_catatan.set("")
        self.muat_data()

    def hapus(self):
        terpilih = self.tabel.selection()
        if not terpilih:
            messagebox.showwarning("Pilih data", "Pilih transaksi yang akan dihapus.")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus transaksi yang dipilih?"):
            return
        for item in terpilih:
            id_transaksi = self.tabel.item(item)["values"][0]
            self.conn.execute("DELETE FROM transaksi WHERE id=?", (id_transaksi,))
        self.conn.commit()
        self.muat_data()

    def ekspor(self):
        hasil = ekspor_excel(self.conn)
        messagebox.showinfo("Ekspor berhasil", f"Data diekspor ke berkas:\n{hasil}")

    def tutup(self):
        self.conn.close()
        self.destroy()


def jalankan_gui():
    AplikasiKeuangan().mainloop()


if __name__ == "__main__":
    jalankan_gui()