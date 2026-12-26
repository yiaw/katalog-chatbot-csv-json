import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from cek_duplikat import cari_duplikat, main


def tulis(teks):
    f = tempfile.NamedTemporaryFile(
        "w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(teks)
    f.close()
    return f.name


class CekDuplikatTest(unittest.TestCase):
    def test_bersih(self):
        path = tulis("nama,harga,kategori,keterangan\n"
                     "Kopi Susu,15000,minuman,x\nTeh Melati,7000,minuman,y\n")
        self.assertEqual(cari_duplikat(path), {})
        self.assertEqual(main([path]), 0)

    def test_duplikat_beda_huruf_dan_spasi(self):
        path = tulis("nama,harga,kategori,keterangan\n"
                     "Kopi Susu,15000,minuman,x\n"
                     "Teh Melati,7000,minuman,y\n"
                     "kopi  susu,16000,minuman,z\n")
        self.assertEqual(cari_duplikat(path), {"kopi susu": [2, 4]})
        self.assertEqual(main([path]), 1)

    def test_csv_titik_koma_dan_bom(self):
        path = tulis("\ufeffnama;harga;kategori;keterangan\n"
                     "Kopi Susu;15000;minuman;x\nKopi Susu;15000;minuman;y\n")
        self.assertEqual(cari_duplikat(path), {"kopi susu": [2, 3]})

    def test_header_tanpa_nama(self):
        path = tulis("produk,harga\nKopi,15000\n")
        with self.assertRaises(ValueError):
            cari_duplikat(path)
        self.assertEqual(main([path]), 2)

    def test_salah_pakai(self):
        self.assertEqual(main([]), 2)


if __name__ == "__main__":
    unittest.main()
