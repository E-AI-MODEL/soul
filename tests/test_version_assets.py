from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from scripts.version_assets import version_assets

class VersionAssetsTests(unittest.TestCase):
    def fixture(self, path, css, js):
        (path/'assets').mkdir(parents=True)
        (path/'verhalen').mkdir()
        (path/'assets/book.css').write_bytes(css)
        (path/'assets/book.js').write_bytes(js)
        (path/'assets/picture.webp').write_bytes(b'unchanged-art')
        html=b'''<!doctype html>\n<link rel="stylesheet" href="/assets/book.css"><script defer src='../assets/book.js'></script>\n<link href="https://example.test/book.css" rel="stylesheet">\n<script src="//other.test/book.js"></script><img src="/assets/picture.webp">\n<!-- <link href="/assets/book.css"> -->\n<script>const raw = '<link href="/assets/book.css">';</script>'''
        (path/'verhalen/index.html').write_bytes(html)
        return html

    def test_change_versions_and_preserve_originals(self):
        with TemporaryDirectory() as t:
            root=Path(t); old=root/'old'; new=root/'new'
            old_css=b'.picture-book{display:grid}';new_css=b'.picture-book{display:block}'
            old_js=b'var old=true;';new_js=b'var old=false;'
            self.fixture(old,old_css,old_js); self.fixture(new,new_css,new_js)
            a=version_assets(old); b=version_assets(new)
            for name,data in [('book.css',new_css),('book.js',new_js)]:
                logical='assets/'+name
                self.assertNotEqual(a[logical],b[logical]);self.assertIn(sha256(data).hexdigest(),b[logical]);self.assertEqual((new/b[logical]).read_bytes(),data);self.assertEqual((new/logical).read_bytes(),data)
            self.assertEqual((new/'assets/picture.webp').read_bytes(),b'unchanged-art')
            html=(new/'verhalen/index.html').read_text()
            self.assertIn('/'+b['assets/book.css'],html);self.assertIn('../'+b['assets/book.js'],html)
            self.assertIn('https://example.test/book.css',html);self.assertIn('//other.test/book.js',html)
            self.assertIn('<!-- <link href="/assets/book.css"> -->',html)
            self.assertIn("const raw = '<link href=\"/assets/book.css\">'",html)
            before={p.relative_to(new):p.read_bytes() for p in new.rglob('*') if p.is_file()}
            version_assets(new)
            self.assertEqual(before,{p.relative_to(new):p.read_bytes() for p in new.rglob('*') if p.is_file()})

    def test_missing_local_entrypoint_blocks_build(self):
        with TemporaryDirectory() as t:
            p=Path(t);(p/'index.html').write_text('<script src="/missing.js"></script>')
            with self.assertRaisesRegex(ValueError,'Missing executable/style asset'): version_assets(p)

    def test_security_and_html_revalidation_headers(self):
        headers=(Path(__file__).resolve().parents[1]/'source/public/_headers').read_text()
        self.assertIn('Cache-Control: no-cache, max-age=0, must-revalidate',headers)
        self.assertIn("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'",headers)
