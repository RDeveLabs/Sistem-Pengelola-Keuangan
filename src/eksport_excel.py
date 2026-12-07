"""
Modul Ekspor Excel - Dikerjakan oleh Anggota 1
Tugas: mengekspor data transaksi ke berkas Excel (.xlsx).
Membutuhkan pustaka openpyxl:  pip install openpyxl
Jika openpyxl belum terpasang, data diekspor ke CSV (tetap bisa dibuka di Excel).
"""
import csv

from src.utils import rupiah

KOLOM = ["ID", "Tanggal", "Jenis", "Kategori", "Jumlah (Rp)", "Catatan"]


def ambil_data(conn):
    return conn.execute(
        "SELECT id, tanggal, jenis, kategori, jumlah, catatan "
        "FROM transaksi ORDER BY tanggal, id"
    ).fetchall()


def ekspor_excel(conn, nama_file="laporan_keuangan.xlsx"):
    """Mengekspor data ke Excel dan mengembalikan nama berkas hasil."""
    data = ambil_data(conn)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        nama_csv = nama_file.replace(".xlsx", ".csv")
        with open(nama_csv, "w", newline="", encoding="utf-8-sig") as f:
            penulis = csv.writer(f)
            penulis.writerow(KOLOM)
            penulis.writerows(data)
        return nama_csv

    wb = Workbook()

    # Sheet 1: daftar transaksi
    ws = wb.active
    ws.title = "Transaksi"
    ws.append(KOLOM)
    for sel in ws[1]:
        sel.font = Font(bold=True, color="FFFFFF")
        sel.fill = PatternFill("solid", fgColor="305496")
    for baris in data:
        ws.append(list(baris))
    for huruf, lebar in zip("ABCDEF", (6, 14, 14, 16, 16, 30)):
        ws.column_dimensions[huruf].width = lebar
    for sel in ws["E"][1:]:
        sel.number_format = "#,##0"

    # Sheet 2: ringkasan
    masuk = sum(b[4] for b in data if b[2] == "pemasukan")
    keluar = sum(b[4] for b in data if b[2] == "pengeluaran")
    rs = wb.create_sheet("Ringkasan")
    rs.append(["Keterangan", "Jumlah (Rp)"])
    rs.append(["Total pemasukan", masuk])
    rs.append(["Total pengeluaran", keluar])
    rs.append(["Saldo", masuk - keluar])
    for sel in rs[1]:
        sel.font = Font(bold=True)
    rs.column_dimensions["A"].width = 22
    rs.column_dimensions["B"].width = 16
    for sel in rs["B"][1:]:
        sel.number_format = "#,##0"

    wb.save(nama_file)
    return nama_file


def ekspor_cli(conn):
    """Dipanggil dari menu terminal."""
    print("\n--- Ekspor ke Excel ---")
    hasil = ekspor_excel(conn)
    print(f"Data berhasil diekspor ke berkas: {hasil}")