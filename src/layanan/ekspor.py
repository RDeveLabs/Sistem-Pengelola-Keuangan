"""Ekspor Excel."""
import io

from openpyxl import Workbook

def excel(baris):
    wb = Workbook()
    wb.active.append(["ID", "Tanggal", "Jenis", "Kategori", "Jumlah (Rp)", "Catatan"])
    for r in baris:
        wb.active.append(list(r))
    for k, lebar in zip("ABCDEF", (6, 14, 14, 18, 16, 30)):
        wb.active.column_dimensions[k].width = lebar
    hasil = io.BytesIO()
    wb.save(hasil)
    return hasil.getvalue()
