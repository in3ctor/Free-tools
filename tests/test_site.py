"""Fast checks for settings, theming and the generated site. Run:  python3 -m unittest discover -s tests -v"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def build_with(cfg, brand_files=None):
    """Build into a temp dir with a temp config dir. Returns (dist, cfgdir)."""
    tmp = tempfile.mkdtemp(prefix='in3t-'); cdir = os.path.join(tmp, 'config'); out = os.path.join(tmp, 'dist')
    os.makedirs(os.path.join(cdir, 'brand'))
    for name, data in (brand_files or {}).items():
        open(os.path.join(cdir, 'brand', name), 'wb').write(data)
    json.dump(cfg, open(os.path.join(cdir, 'site.json'), 'w'))
    env = dict(os.environ, IN3CTOR_CONFIG_DIR=cdir, IN3CTOR_OUT=out)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError('build failed: ' + r.stderr[-2000:] + r.stdout[-2000:])
    return out, tmp


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


class TestConfig(unittest.TestCase):
    def test_validators(self):
        import siteconfig as SC
        self.assertEqual(SC.valid_hex('#12abEF'), '')
        self.assertTrue(SC.valid_hex('123'))
        self.assertEqual(SC.valid_domain('example.com'), '')
        self.assertEqual(SC.norm_domain('example.com'), 'https://example.com')
        self.assertEqual(SC.norm_domain('localhost:8080'), 'http://localhost:8080')
        self.assertTrue(SC.valid_domain('https://example.com/sub/path'))
        self.assertTrue(SC.valid_port('70000')); self.assertEqual(SC.valid_port('8080'), '')
        self.assertTrue(SC.valid_name('<script>')); self.assertEqual(SC.valid_name('My Tools'), '')
        self.assertTrue(SC.valid_email('nope')); self.assertEqual(SC.valid_email(''), '')
        self.assertTrue(SC.valid_url('javascript:alert(1)'))

    def test_bad_config_is_rejected(self):
        tmp = tempfile.mkdtemp(); json.dump({'colors': {'primary': 'red'}, 'languages': {'default': 'xx'}}, open(os.path.join(tmp, 'site.json'), 'w'))
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], env=dict(os.environ, IN3CTOR_CONFIG_DIR=tmp, IN3CTOR_OUT=os.path.join(tmp, 'd')),
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('colors.primary', r.stderr + r.stdout); self.assertIn('languages.default', r.stderr + r.stdout)
        shutil.rmtree(tmp)


class TestCustomBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = {
            'site': {'name': 'Acme Tools', 'domain': 'https://tools.acme.test', 'tagline': 'Handy'},
            'colors': {'background': '#FAF6EF', 'light': '#F1DEC4', 'accent': '#E0A96D', 'primary': '#9A5B22', 'dark': '#3A2414'},
            'languages': {'default': 'ar', 'enabled': ['ar', 'en', 'fr']},
            'tools': {'categories': ['pdf', 'qr']},
            'contact': {'email': 'hi@acme.test', 'support_url': 'https://acme.test/donate'},
            'social': {'github': 'https://github.com/acme'},
            'projects': [{'name': 'Acme Docs', 'url': 'https://docs.acme.test', 'description': 'Docs'}],
            'brand': {'footer_art': 'none'},
        }
        cls.dist, cls.tmp = build_with(cls.cfg)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_default_language_at_root(self):
        home = read(self.dist, 'index.html')
        self.assertIn('<html lang="ar" dir="rtl">', home)
        self.assertTrue(os.path.exists(os.path.join(self.dist, 'en', 'index.html')))
        self.assertFalse(os.path.exists(os.path.join(self.dist, 'de')))   # not enabled
        self.assertIn('hreflang="x-default" href="https://tools.acme.test/"', home)
        self.assertIn('<html lang="en" dir="ltr">', read(self.dist, 'en', 'index.html'))

    def test_identity(self):
        home = read(self.dist, 'en', 'index.html')
        self.assertIn('Acme Tools', home)
        self.assertIn('mailto:hi@acme.test', home)
        self.assertIn('https://acme.test/donate', home)
        self.assertIn('https://github.com/acme', home)
        self.assertIn('Acme Docs', home)
        self.assertNotIn('class="skyline"', home)          # footer_art none
        self.assertIn('<link rel="canonical" href="https://tools.acme.test/en/">', home)

    def test_colors_in_theme(self):
        css = read(self.dist, 'assets', 'theme.css')
        for v in self.cfg['colors'].values():
            self.assertIn(v, css)

    def test_categories_filtered(self):
        self.assertTrue(os.path.exists(os.path.join(self.dist, 'merge-pdf', 'index.html')) or os.path.exists(os.path.join(self.dist, 'en', 'merge-pdf', 'index.html')))
        self.assertFalse(os.path.exists(os.path.join(self.dist, 'en', 'compress-image')))
        home = read(self.dist, 'en', 'index.html')
        self.assertNotIn('/en/category/images/', home)       # sidebar too

    def test_no_original_identity_leaks(self):
        bad = re.compile(r'in3ctor\.com|admin@in3ctor|8amer|buymeacoffee|Abdullah|عبدالله|avatar-64', re.I)
        hits = []
        for d, _, files in os.walk(self.dist):
            if os.path.join('assets', 'lib') in d: continue
            for f in files:
                if f.endswith(('.html', '.xml', '.txt', '.webmanifest', '.css', '.js')):
                    s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
                    m = bad.search(s)
                    if m: hits.append((os.path.join(d, f), m.group(0)))
        self.assertEqual(hits[:5], [])

    def test_sitemap_and_robots(self):
        sm = read(self.dist, 'sitemap.xml')
        self.assertIn('<loc>https://tools.acme.test/</loc>', sm)
        self.assertIn('hreflang="fr"', sm)
        self.assertNotIn('hreflang="de"', sm)
        self.assertIn('Sitemap: https://tools.acme.test/sitemap.xml', read(self.dist, 'robots.txt'))

    def test_sprites_are_valid_xml(self):
        import xml.dom.minidom as M
        for f in ('icons.svg', 'pixel-icons.svg', 'brand.svg'):
            M.parse(os.path.join(self.dist, 'assets', f))


class TestLogo(unittest.TestCase):
    def test_custom_logo_and_noindex(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Pillow not installed')
        import io
        b = io.BytesIO(); Image.new('RGBA', (300, 200), '#123456').save(b, 'PNG')
        dist, tmp = build_with({'site': {'name': 'Logo Test'}, 'brand': {'logo': 'brand/mylogo.png'}, 'seo': {'indexable': False},
                                'languages': {'enabled': ['en']}, 'tools': {'categories': ['text']}}, {'mylogo.png': b.getvalue()})
        try:
            home = read(dist, 'index.html')
            self.assertIn('/assets/brand/logo-64.webp', home)
            self.assertIn('<meta name="robots" content="noindex">', home)
            self.assertIn('Disallow: /', read(dist, 'robots.txt'))
            for f in ('favicon-32.png', 'icon-192.png', 'og.png'):
                self.assertTrue(os.path.exists(os.path.join(dist, 'assets', f)), f)
            self.assertTrue(os.path.exists(os.path.join(dist, 'favicon.ico')))
        finally:
            shutil.rmtree(tmp)


if __name__ == '__main__':
    unittest.main()
