<p align="center"><img src="assets/logo.svg" alt="Logo katalog-chatbot-csv-json" width="96"></p>

# Katalog Chatbot CSV ke JSON

Produk toko yang disimpan di CSV sederhana diubah menjadi JSON terstruktur siap pakai chatbot, lengkap dengan id produk, kata kunci pencarian sederhana, dan ringkasan jumlah produk per kategori. Baris CSV yang rusak ditolak dengan pesan jelas berisi nomor baris dan sebabnya, disimpan di field `baris_ditolak`, bukan dibuang diam-diam.

Hanya pustaka standar Python 3, tanpa dependensi.

## Pakai

```bash
python3 generator.py data/contoh_produk.csv output/katalog.json
python3 -m unittest discover -s tests -v
```

Format CSV wajib: header `nama,harga,kategori,keterangan`. Harga boleh `7000`, `8.500`, atau `Rp8.500`. CSV dari Excel locale Indonesia (pemisah titik koma `;`, ada BOM) juga diterima; keterangan yang mengandung titik koma bungkus tanda kutip. Kode keluar 0 jika semua baris valid, 1 jika ada baris ditolak, 2 jika cara pakai salah.

Data di `data/contoh_produk.csv` fiktif berlabel contoh.

Dikembangkan bersama tim agen pemilik. Lisensi MIT.
