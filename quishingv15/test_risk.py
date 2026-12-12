import unittest
from risk import *
class Smoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=joblib.load('model.joblib')
    def test_invalid(self):
        for u in [None,'','javascript:void(0)','http://','https://a.test:99999','ftp://a.test','https://a.test/a b']:
            self.assertEqual(predict(u,self.b)['decision'],'invalid')
    def test_equal(self):
        a='https://example.com/a?id=2'
        b='http://WWW.example.com/a?UTM_medium=x&id=2'
        self.assertEqual(parts(a),parts(b))
        self.assertEqual(predict(a,self.b),predict(b,self.b))
    def test_preserve(self):
        self.assertNotEqual(parts('https://example.com/'),parts('https://example.com/?id=2'))
    def test_contract(self):
        r=predict('https://example.com/',self.b)
        self.assertFalse(r['deployment_ready'])
        self.assertTrue(0<=r['score']<=1)
        self.assertEqual(r['decision']=='alert',r['score']>=r['threshold'])
    def test_compatibility(self):
        from tahmin import tahmin_et
        u='https://example.com/'
        a=tahmin_et(u)
        self.assertEqual(a['model_skoru'],predict(u,self.b)['score'])
        self.assertEqual(a['etiket'],int(a['model_skoru']>=a['esik']))
        with self.assertRaises(ValueError):tahmin_et('invalid')
    def test_campaign(self):
        a='https://example.com/page?id=1'
        self.assertEqual(predict(a,self.b),predict(a+'&campaign=qr&ref=summer',self.b))
        self.assertNotEqual(clean(parts(a)),clean(parts(a+'&ref=https%3A%2F%2Fexample.org',)))
    def test_corrupt_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/'lock.json').write_bytes(Path('lock.json').read_bytes())
            (p/'model.joblib').write_bytes(b'broken')
            with self.assertRaisesRegex(ValueError,'bütünlük'):verified_model(p)
    def test_no_model(self):
        from unittest.mock import patch
        import tahmin
        with patch.object(tahmin,'load_model',side_effect=FileNotFoundError):
            r=tahmin.degerlendir('https://example.com/')
            self.assertIsNone(r['etiket'])
            self.assertEqual(r['durum'],'unavailable')
            with self.assertRaises(RuntimeError):tahmin.tahmin_et('https://example.com/')
    def test_nonfinite(self):
        from unittest.mock import patch
        import tahmin
        with patch('risk.score',return_value=[float('nan')]):
            self.assertEqual(tahmin.degerlendir('https://example.com/')['durum'],'unavailable')
    def test_offline(self):
        import tahmin
        from unittest.mock import patch
        with patch('socket.getaddrinfo',side_effect=AssertionError) as dns:
            self.assertIn(tahmin.degerlendir('https://example.com/')['etiket'],[0,1])
            dns.assert_not_called()
    def test_invalid_contract(self):
        from tahmin import degerlendir
        for u in [None,{},'x'*8193,'https://a.test/\n','https://[','file:///a']:
            r=degerlendir(u)
            self.assertEqual(r['durum'],'invalid')
            self.assertIsNone(r['etiket'])
    def test_qr_image(self):
        import io,zxingcpp
        from qr_input import qr_degerlendir
        from PIL import Image
        u='https://example.com/'
        a=zxingcpp.create_barcode(u,zxingcpp.BarcodeFormat.QRCode)
        buf=io.BytesIO()
        Image.fromarray(np.asarray(zxingcpp.write_barcode_to_image(a,size_hint=300))).save(buf,format='PNG')
        self.assertEqual(qr_degerlendir(buf.getvalue())['model_skoru'],predict(u,self.b)['score'])
    def test_unreadable(self):
        from qr_input import qr_degerlendir
        for b in (b'',None,b'not an image'):
            self.assertIsNone(qr_degerlendir(b)['etiket'])
    def test_ambiguous(self):
        from unittest.mock import patch
        from qr_input import qr_degerlendir
        with patch('qr_input.decode_qr',return_value=['https://example.com/']*2):
            self.assertEqual(qr_degerlendir(b'x')['durum'],'unreadable')
