"""Opens every tool page in a headless browser, feeds it sample input and checks for JavaScript errors and empty output.

  python3 tests/smoke.py [--dist DIR] [--lang en] [--filter slug-part] [--shard 0/4]

Needs: pip install playwright Pillow && python -m playwright install chromium
"""
import argparse, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument('--dist', default=os.path.join(ROOT, 'dist')); ap.add_argument('--lang', default='')
ap.add_argument('--filter', default=''); ap.add_argument('--shard', default='0/1')
ap.add_argument('--fixtures', default=os.path.join(HERE, '__out__', 'fixtures'))
a = ap.parse_args()
SI, SN = map(int, a.shard.split('/')); PORT = 8765 + SI
if not os.path.exists(os.path.join(a.fixtures, 'a.pdf')):
    subprocess.run([sys.executable, os.path.join(HERE, 'make_fixtures.py'), a.fixtures], check=True)

sys.path.insert(0, ROOT)
import catalog as C  # noqa: E402
eng_of = {p['slug']: p['engine'] for p in C.PAGES}
pre = '' if not a.lang else '/' + a.lang

FF = {'vconvert', 'aconvert', 'vcompress', 'mtrim', 'mextract', 'vmute', 'vspeed', 'vrotate', 'vresize', 'v2gif', 'gif2mp4', 'volume', 'vreverse', 'vframe'}
SAMPLE_TEXT = {
    'json': '{"b":1,"a":[1,2,{"c":"س"}]}', 'jsoncsv': '[{"a":1,"b":"x"},{"a":2,"b":"y"}]', 'yaml': 'a: 1\nb:\n  - x\n  - y',
    'xml': '<a><b x="1">hi</b><c/></a>', 'json2xml': '{"a":{"b":[1,2]}}', 'jwt': 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMiLCJpYXQiOjE3MDAwMDAwMDB9.sig',
    'base64': 'مرحبا hello', 'base32': 'hello', 'querystr': 'https://a.com/?x=1&y=2&y=3', 'csvtable': 'a,b\n1,2',
    'sqlfmt': 'select a,b from t where x=1 and y=2', 'beautify': '<div><p>hi</p></div>', 'textbin': 'Hi',
}
SLUG_TEXT = {'base64-decode': 'aGVsbG8gd29ybGQ=', 'binary-to-text': '01001000 01101001', 'json-to-yaml': '{"a":1,"b":[1,2]}',
             'extract-phone-numbers': 'Call +1 202 555 0143 or (202) 555-0199 today'}
# These need an extra choice from the user (password, key, page order, drawn signature) before they produce output,
# so the test only checks that they load and accept input without JavaScript errors.
INTERACTIVE = {'encrypt-text', 'hmac-generator', 'sign-pdf', 'reorder-pdf-pages', 'delete-pdf-pages'}
DEFAULT_TEXT = 'Hello World hello world 123 test@x.com https://example.com #tag\nسلام عليكم ١٢٣\nHello World'

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', a.dist], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
results = []
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(accept_downloads=True)
        ctx.route(re.compile(r'^https?://(?!localhost|127\.0\.0\.1).*'), lambda r: r.abort())   # prove nothing needs the network
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text else None)
        slugs = [p['slug'] for p in C.PAGES if a.filter in p['slug'] or a.filter == p['engine']][SI::SN]
        for slug in slugs:
            errs.clear(); eng = eng_of[slug]; note = ''
            try:
                r = pg.goto(f'http://localhost:{PORT}{pre}/{slug}/', wait_until='domcontentloaded', timeout=20000)
                if not r or r.status != 200: note = f'HTTP {r.status if r else "?"}'
                pg.wait_for_timeout(150)
                if note: pass
                elif pg.query_selector('#in') and pg.query_selector('#out'):
                    pg.fill('#in', SLUG_TEXT.get(slug) or SAMPLE_TEXT.get(eng, DEFAULT_TEXT))
                    pg.wait_for_timeout(250)
                    out = pg.input_value('#out')
                    if slug not in INTERACTIVE and (out.startswith('⚠️') or not out.strip()): note = 'text-out: ' + out[:80]
                elif pg.query_selector('#drop input[type=file]'):
                    acc = pg.get_attribute('#drop input[type=file]', 'accept') or ''
                    fx = None
                    if 'svg' in acc and 'image/*' not in acc: fx = 'a.svg'
                    elif 'image' in acc: fx = 'a.jpg'
                    elif 'pdf' in acc: fx = 'a.pdf'
                    elif 'audio' in acc or 'video' in acc: fx = 'a.wav'
                    if fx:
                        pg.set_input_files('#drop input[type=file]', os.path.join(a.fixtures, fx))
                        pg.wait_for_timeout(500)
                        go = pg.query_selector('#go')
                        if go and go.is_visible() and slug not in INTERACTIVE:
                            go.click(); pg.wait_for_timeout(300 if eng in FF else 1800)
                            if not pg.query_selector_all('#res li') and eng not in FF: note = 'no results'
            except Exception as ex:
                note = 'EXC ' + str(ex)[:120]
            bad = errs or note
            results.append((slug, errs[:3], note))
            print(('FAIL ' if bad else 'ok   ') + slug, (errs[:2], note) if bad else '', flush=True)
        br.close()
finally:
    srv.terminate()
fails = [r for r in results if r[1] or r[2]]
print(f'\n{len(results)} pages, {len(fails)} failing')
sys.exit(1 if fails else 0)
