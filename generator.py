#!/usr/bin/env python3
"""Generator katalog chatbot dari CSV sederhana menjadi JSON.

Kolom CSV wajib: nama,harga,kategori,keterangan
Baris rusak ditolak dengan pesan jelas berisi nomor baris dan sebabnya.
Hanya memakai pustaka standar Python.
"""
import csv
import json
import re
import sys
from collections import Counter

KOLOM_WAJIB = ["nama", "harga", "kategori", "keterangan"]
STOPWORD = {
    "dan", "yang", "di", "ke", "dari", "untuk", "dengan", "atau",
    "ini", "itu", "per", "pcs", "pak",
}


def buat_kata_kunci(*teks_list):
    kata = set()
    for teks in teks_list:
        for token in re.findall(r"[a-z0-9]+", teks.lower()):
            if token not in STOPWORD and len(token) > 1:
                kata.add(token)
    return sorted(kata)


def parse_harga(nilai, nomor_baris):
    teks = nilai.strip().replace(".", "").replace(" ", "")
    if teks.lower().startswith("rp"):
        teks = teks[2:]
    if not teks.isdigit():
        raise ValueError(
            "baris %d: harga tidak valid: %r, harus bilangan bulat >= 0"
            % (nomor_baris, nilai)
        )
    harga = int(teks)
    if harga < 0:
        raise ValueError("baris %d: harga negatif: %r" % (nomor_baris, nilai))
    return harga


def baca_csv(path):
    produk = []
    ditolak = []
    # utf-8-sig membuang BOM dari Excel; Excel locale Indonesia
    # mengekspor CSV dengan pemisah titik koma, bukan koma.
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
        if header != KOLOM_WAJIB:
            raise ValueError(
                "header tidak sesuai: %r, wajib %r" % (header, KOLOM_WAJIB)
            )
        for nomor, row in enumerate(reader, start=2):
            if not row or all(not c.strip() for c in row):
                ditolak.append({
                    "baris": nomor,
                    "pesan": "baris %d: baris kosong" % nomor,
                    "isi": row,
                })
                continue
            if len(row) != len(KOLOM_WAJIB):
                ditolak.append({
                    "baris": nomor,
                    "pesan": "baris %d: jumlah kolom %d, wajib %d"
                             % (nomor, len(row), len(KOLOM_WAJIB)),
                    "isi": row,
                })
                continue
            nama, harga_teks, kategori, keterangan = [c.strip() for c in row]
            if not nama:
                ditolak.append({
                    "baris": nomor,
                    "pesan": "baris %d: nama produk kosong" % nomor,
                    "isi": row,
                })
                continue
            if not kategori:
                ditolak.append({
                    "baris": nomor,
                    "pesan": "baris %d: kategori kosong" % nomor,
                    "isi": row,
                })
                continue
            try:
                harga = parse_harga(harga_teks, nomor)
            except ValueError as e:
                ditolak.append({"baris": nomor, "pesan": str(e), "isi": row})
                continue
            produk.append({
                "id": "P%03d" % (len(produk) + 1),
                "nama": nama,
                "harga": harga,
                "kategori": kategori,
                "keterangan": keterangan,
                "kata_kunci": buat_kata_kunci(nama, kategori, keterangan),
            })
    return produk, ditolak


def bangun_katalog(produk, ditolak, sumber):
    ringkasan = dict(sorted(Counter(p["kategori"] for p in produk).items()))
    return {
        "meta": {
            "sumber": sumber,
            "label_data": "contoh fiktif",
            "total_produk": len(produk),
            "total_ditolak": len(ditolak),
        },
        "ringkasan_kategori": ringkasan,
        "produk": produk,
        "baris_ditolak": ditolak,
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("pakai: python3 generator.py <input.csv> <output.json>",
              file=sys.stderr)
        return 2
    produk, ditolak = baca_csv(argv[0])
    katalog = bangun_katalog(produk, ditolak, argv[0])
    with open(argv[1], "w", encoding="utf-8") as f:
        json.dump(katalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for item in ditolak:
        print("DITOLAK: " + item["pesan"], file=sys.stderr)
    print("selesai: %d produk, %d baris ditolak -> %s"
          % (len(produk), len(ditolak), argv[1]))
    return 1 if ditolak else 0


if __name__ == "__main__":
    raise SystemExit(main())
