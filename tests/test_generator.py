import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from generator import baca_csv, bangun_katalog, parse_harga, main
def tulis(teks):
    f=tempfile.NamedTemporaryFile("w",suffix=".csv",delete=False,encoding="utf-8"); f.write(teks); f.close(); return f.name
class T(unittest.TestCase):
    def test_valid(self):
        p,d=baca_csv(tulis("nama,harga,kategori,keterangan\nContoh Kopi,15000,minuman,enak\n")); self.assertEqual((len(p),len(d)),(1,0))
    def test_harga_rp(self): self.assertEqual(parse_harga("Rp8.500",2),8500)
    def test_harga_titik(self): self.assertEqual(parse_harga("8.500",2),8500)
    def test_baris_rusak(self):
        p,d=baca_csv(tulis("nama,harga,kategori,keterangan\nContoh,abc,minuman,x\n")); self.assertEqual(len(d),1); self.assertEqual(d[0]["baris"],2)
    def test_header_salah(self):
        with self.assertRaises(ValueError): baca_csv(tulis("a,b,c,d\n1,2,3,4\n"))
    def test_katalog(self):
        p,d=baca_csv(tulis("nama,harga,kategori,keterangan\nContoh Kopi,15000,minuman,enak\n"))
        k=bangun_katalog(p,d,"contoh.csv"); self.assertEqual(k["ringkasan_kategori"]["minuman"],1); self.assertTrue(k["produk"][0]["kata_kunci"])
    def test_csv_titik_koma_excel(self):
        p,d=baca_csv(tulis("nama;harga;kategori;keterangan\nContoh Kopi;Rp15.000;minuman;enak; hangat\n"))
        # keterangan tanpa tanda kutip berisi titik koma = kolom berlebih, ditolak jelas
        self.assertEqual((len(p),len(d)),(0,1))
        p,d=baca_csv(tulis('nama;harga;kategori;keterangan\nContoh Kopi;Rp15.000;minuman;"enak; hangat"\n'))
        self.assertEqual((len(p),len(d)),(1,0)); self.assertEqual(p[0]["harga"],15000)
        self.assertEqual(p[0]["keterangan"],"enak; hangat")
    def test_csv_bom_excel(self):
        p,d=baca_csv(tulis("\ufeffnama,harga,kategori,keterangan\nContoh Kopi,15000,minuman,enak\n"))
        self.assertEqual((len(p),len(d)),(1,0))
    def test_main(self):
        masuk=tulis("nama,harga,kategori,keterangan\nContoh Kopi,15000,minuman,enak\n")
        keluar=masuk+".json"; self.assertEqual(main([masuk,keluar]),0)
        self.assertEqual(json.loads(Path(keluar).read_text())["meta"]["total_produk"],1)
if __name__=="__main__": unittest.main()
