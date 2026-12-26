#!/usr/bin/env python3
"""Cek nama produk duplikat di CSV katalog sebelum dibuat JSON-nya.

Chatbot menjawab berdasarkan nama produk, jadi dua baris dengan nama yang
sama (beda huruf besar/kecil atau spasi berlebih tetap dihitung sama) bikin
jawaban ambigu. Alat ini melaporkan setiap nama duplikat beserta nomor
barisnya, supaya diperbaiki di CSV sumber, bukan ketahuan sesudah katalog
dipakai.

Pemakaian: python3 tools/cek_duplikat.py <katalog.csv>
Kode keluar: 0 bersih, 1 ada duplikat, 2 salah pakai/header tidak sesuai.
Hanya pustaka standar. Pemisah koma dan titik koma (ekspor Excel Indonesia)
dua-duanya diterima, BOM Excel dibuang.
"""
import csv
import re
import sys
from collections import defaultdict


def normalisasi(nama):
    return re.sub(r"\s+", " ", nama.strip().lower())


def cari_duplikat(path):
    """Kembalikan dict nama ternormalisasi -> daftar nomor baris (>1)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        baris_pertama = f.readline()
        f.seek(0)
        pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
        reader = csv.reader(f, delimiter=pemisah)
        try:
            header = next(reader)
        except StopIteration:
            raise ValueError("file kosong: header tidak ditemukan")
        header = [h.strip().lower() for h in header]
        if "nama" not in header:
            raise ValueError("header tidak punya kolom 'nama': %r" % (header,))
        kolom_nama = header.index("nama")
        baris_per_nama = defaultdict(list)
        for nomor, row in enumerate(reader, start=2):
            if kolom_nama >= len(row):
                continue
            nama = normalisasi(row[kolom_nama])
            if nama:
                baris_per_nama[nama].append(nomor)
    return {n: b for n, b in sorted(baris_per_nama.items()) if len(b) > 1}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("pakai: python3 tools/cek_duplikat.py <katalog.csv>",
              file=sys.stderr)
        return 2
    try:
        duplikat = cari_duplikat(argv[0])
    except (OSError, ValueError) as exc:
        print("gagal membaca %s: %s" % (argv[0], exc), file=sys.stderr)
        return 2
    if not duplikat:
        print("bersih: tidak ada nama produk duplikat di %s" % argv[0])
        return 0
    for nama, baris in duplikat.items():
        print("DUPLIKAT: %r di baris %s"
              % (nama, ", ".join(str(b) for b in baris)))
    print("total %d nama duplikat, perbaiki CSV lalu jalankan generator lagi"
          % len(duplikat))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
