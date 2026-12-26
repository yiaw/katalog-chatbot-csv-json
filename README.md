<p align="center"><img src="assets/logo.svg" alt="katalog-chatbot-csv-json logo" width="96"></p>

# katalog-chatbot-csv-json

Convert a simple product CSV into structured JSON a chatbot can use, with rejected rows reported instead of silently dropped.

![License MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3](https://img.shields.io/badge/python-3-blue)

Built for Indonesian small shops (UMKM) whose catalog lives in a spreadsheet. Pure Python 3 standard library, no dependencies.

## Features

- Product IDs, simple search keywords, and per-category counts in the output JSON
- Invalid rows rejected with line number and reason, collected in the `baris_ditolak` field
- Prices accepted as `7000`, `8.500`, or `Rp8.500`
- Indonesian Excel CSV accepted: semicolon delimiter and BOM handled

## Usage

```bash
python3 generator.py data/contoh_produk.csv output/katalog.json
python3 -m unittest discover -s tests -v
```

Required CSV header: `nama,harga,kategori,keterangan`. Quote fields that contain semicolons. Exit code 0 means every row was valid, 1 means some rows were rejected, 2 means incorrect usage.

## How it works

The generator parses each row, validates name, price, and category, then emits one JSON catalog plus a rejection report. Sample data in `data/contoh_produk.csv` is fictional and labeled as an example.

## Limitations

Keyword search is intentionally simple substring matching, not a search engine. Prices are whole rupiah amounts; there is no currency conversion or stock tracking.

## License

MIT. See [LICENSE](LICENSE).
