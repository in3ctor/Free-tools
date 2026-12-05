#!/usr/bin/env python3
"""in3ctor static site builder (open-source edition). Settings come from config/site.json — see siteconfig.py.

 — multilingual (12 languages), one page per tool.

  engines/<engine>.html  : tool UI + logic. First comment = JSON meta with English strings under "en".
                           In HTML use {{key}} (engine string) or {{ui.key}} (shared). In <script> use L.key / L['ui.key'] and P (page params).
  catalog.py             : categories, families and the list of pages (slug -> engine + params).
  i18n/<lang>.json       : translations, flat {key: text}. Missing keys fall back to English.
"""
import json, os, re, shutil, html, datetime, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
import icons as IC
import pixel_icons as PX
import brand_art as BA
import siteconfig as SCF
import brandkit as BK

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist')

try:
    CFG = SCF.load()
except SCF.ConfigError as ex:
    sys.exit(str(ex))
OUT = os.environ.get('IN3CTOR_OUT') or OUT
DOMAIN = CFG['site']['domain']
HOST = re.sub(r'^https?://', '', DOMAIN)
SITE = CFG['site']['name']
SLUG = re.sub(r'[^a-z0-9]+', '-', SITE.lower()).strip('-') or 'tools'
CONTACT = CFG['contact']; EMAIL = CONTACT.get('email') or ''; SUPPORT_URL = CONTACT.get('support_url') or ''
BMC_ID = CONTACT.get('bmc_widget_id') or ''
DEFAULT_LANG = CFG['languages']['default']
VERSION = datetime.datetime.now().strftime('%Y%m%d%H%M')

LANGS = [  # code, native name, dir
  ('en', 'English', 'ltr'), ('ar', 'العربية', 'rtl'), ('fr', 'Français', 'ltr'), ('es', 'Español', 'ltr'),
  ('tr', 'Türkçe', 'ltr'), ('id', 'Bahasa Indonesia', 'ltr'), ('de', 'Deutsch', 'ltr'), ('pt', 'Português', 'ltr'),
  ('ru', 'Русский', 'ltr'), ('hi', 'हिन्दी', 'ltr'), ('ur', 'اردو', 'rtl'), ('fa', 'فارسی', 'rtl'),
]
if CFG['languages']['enabled'] != 'all':
    LANGS = [l for l in LANGS if l[0] in CFG['languages']['enabled']]
LANGS.sort(key=lambda l: l[0] != DEFAULT_LANG)
LDIR = {c: d for c, _, d in LANGS}
OG_LOCALE = {'en':'en_US','ar':'ar_AR','fr':'fr_FR','es':'es_ES','tr':'tr_TR','id':'id_ID','de':'de_DE','pt':'pt_BR','ru':'ru_RU','hi':'hi_IN','ur':'ur_PK','fa':'fa_IR'}
LIBS = {'pdf-lib': 'pdf-lib.min.js', 'qrcode': 'qrcode.js', 'barcode': 'JsBarcode.all.min.js', 'marked': 'marked.js',
        'yaml': 'js-yaml.min.js', 'beautify': 'beautify.min.js', 'sql': 'sql-formatter.min.js', 'turndown': 'turndown.js',
        'cronstrue': 'cronstrue.min.js', 'gifenc': 'gifenc.js', 'md5': 'md5.min.js', 'bcrypt': 'bcrypt.min.js'}

def e(s): return html.escape(str(s), quote=True)
def prefix(lang): return '' if lang == DEFAULT_LANG else '/' + lang
def url(lang, path=''): return f"{prefix(lang)}/{path}" if path else f"{prefix(lang)}/"

# ---------------------------------------------------------------- strings
EN = {}
def load_engines():
    engines = {}
    for fn in sorted(os.listdir(os.path.join(ROOT, 'engines'))):
        if not fn.endswith('.html'): continue
        name = fn[:-5]
        raw = open(os.path.join(ROOT, 'engines', fn), encoding='utf-8').read()
        m = re.match(r'\s*<!--(.*?)-->', raw, re.S)
        if not m: sys.exit(f'missing meta in engine {fn}')
        try: meta = json.loads(m.group(1))
        except Exception as ex: sys.exit(f'bad meta json in {fn}: {ex}')
        for k, v in meta.get('en', {}).items(): EN[f'{name}.{k}'] = v
        meta['body'] = raw[m.end():].strip()
        engines[name] = meta
    return engines

def load_lang(lang):
    d = {}
    p = os.path.join(ROOT, 'i18n', f'{lang}.json')
    if os.path.exists(p):
        try: d.update(json.load(open(p, encoding='utf-8')))
        except Exception as ex: sys.exit(f'bad json {p}: {ex}')
    folder = os.path.join(ROOT, 'i18n', lang)
    if os.path.isdir(folder):
        for fn in sorted(os.listdir(folder)):
            if fn.endswith('.blk'):  # blocks: '@engine' line followed by one translation per key (keys in sorted order)
                cur, lines = None, []
                def flush():
                    if cur is None: return
                    keys = sorted(k for k in EN if k.startswith(cur + '.'))
                    if len(keys) != len(lines): sys.exit(f'{lang}/{fn}: block @{cur} has {len(lines)} lines, expected {len(keys)}')
                    for k, v in zip(keys, lines):
                        if v != '~': d[k] = v.replace('\\n', '\n')
                for line in open(os.path.join(folder, fn), encoding='utf-8'):
                    line = line.rstrip('\n')
                    if re.fullmatch(r'@[a-z0-9]+', line.strip()):
                        flush(); cur, lines = line.strip()[1:], []
                    elif line.strip(): lines.append(line.strip())
                flush()
                continue
            if not fn.endswith('.tsv'): continue
            for n, line in enumerate(open(os.path.join(folder, fn), encoding='utf-8'), 1):
                line = line.rstrip('\n')
                if not line.strip() or line.startswith('#'): continue
                if '\t' not in line: sys.exit(f'bad tsv line {lang}/{fn}:{n}: {line[:60]}')
                k, v = line.split('\t', 1)
                if k.startswith('p:'):  # compact page line: p:slug<TAB>name<TAB>desc
                    nm, _, ds = v.partition('\t')
                    d[f'page.{k[2:].strip()}.name'] = nm.strip()
                    if ds.strip(): d[f'page.{k[2:].strip()}.desc'] = ds.strip()
                    continue
                if k.startswith('@'):   # engine prefix shorthand: @engine.key
                    k = k[1:]
                d[k.strip()] = v.strip().replace('\\n', '\n')
    return d

class Tr:
    def __init__(self, lang):
        self.lang = lang; self.d = load_lang(lang) if lang != 'en' else {}; self.missing = set()
    def __call__(self, key, **kw):
        if key not in self.d and key in EN and self.lang != 'en':
            for k2 in SAME.get(EN[key], ()):
                if k2 in self.d: self.d[key] = self.d[k2]; break
        if key in self.d: s = self.d[key]
        elif key in EN:
            s = EN[key]
            if self.lang != 'en': self.missing.add(key)
        else: sys.exit(f'unknown string key: {key}')
        for k, v in kw.items(): s = s.replace('{' + k + '}', str(v))
        return s

# ---------------------------------------------------------------- page model
def page_texts(p, t):
    """name, desc for a catalog page in the language of t"""
    def var(v):
        return t(v[1:]) if isinstance(v, str) and v.startswith('@') else v
    vars_ = {k: var(v) for k, v in p.get('vars', {}).items()}
    if p.get('fam'):
        return t(f"fam.{p['fam']}.name", **vars_), t(f"fam.{p['fam']}.desc", **vars_)
    return t(f"page.{p['slug']}.name"), t(f"page.{p['slug']}.desc")

def register_catalog_strings():
    for cid, icon, name, desc in C.CATS:
        EN[f'cat.{cid}.name'] = name; EN[f'cat.{cid}.desc'] = desc
    for f, d in C.FAMS.items():
        EN[f'fam.{f}.name'] = d[0]; EN[f'fam.{f}.desc'] = d[1]
    for k, v in C.WORDS.items(): EN[k] = v
    for p in C.PAGES:
        if not p.get('fam'):
            EN[f"page.{p['slug']}.name"] = p['name']; EN[f"page.{p['slug']}.desc"] = p['desc']
    for k, v in C.UI.items(): EN['ui.' + k] = v

# ---------------------------------------------------------------- icons
ICON_DIR = os.path.join(ROOT, 'vendor', 'tabler-icons', 'icons')
USED_ICONS = set()
DROP_ICONS = {'🎬': 'video', '📄': 'file-type-pdf', '🖼️': 'photo', '✍️': 'signature', '⭐': 'star', '🅰️': 'letter-a', '🅱️': 'letter-b',
              '💧': 'droplet', '📚': 'files', '📷': 'camera', '🔎': 'search', '🔐': 'file-lock', '🖼️➡️📄': 'file-type-pdf', '🧩': 'puzzle',
              '🧬': 'fingerprint', '🧮': 'calculator'}
EMO = {'⬇': 'download', '📋': 'copy', '⇄': 'arrows-left-right', '⇅': 'arrows-up-down', '🔄': 'refresh', '📱': 'device-mobile', '↺': 'rotate',
       '▶': 'player-play', '🔗': 'link', '📧': 'mail', '🗜️': 'file-zip', '🗜': 'file-zip', '📝': 'align-left', '💬': 'message-circle', '📶': 'wifi', '📞': 'phone',
       '✉️': 'message', '✉': 'message', '👤': 'id', '📍': 'map-pin', '📅': 'calendar-event', '🎛️': 'adjustments-horizontal', '🎛': 'adjustments-horizontal',
       '🎲': 'dice-5', '✂️': 'cut', '✂': 'cut', '📐': 'resize', '📄': 'file', '🖼️': 'photo', '🖼': 'photo', '🔢': 'list-numbers', '↻': 'rotate-clockwise',
       '🔃': 'rotate-clockwise', '⏺': 'player-record', '⏸': 'player-pause', '▦': 'layout-grid', '⭕': 'circle', '↔': 'arrows-horizontal',
       '↕': 'arrows-vertical', '✍️': 'signature', '✍': 'signature', '🔀': 'arrows-shuffle', '🪄': 'wand', '🪙': 'coin', '👆': 'hand-finger',
       '📷': 'camera', '🎙️': 'microphone', '🎙': 'microphone', '🎵': 'music', '▢': 'border-radius', '⏩': 'player-track-next', '📸': 'camera',
       '🏷️': 'tag', '🏷': 'tag', '⭐': 'star', '📚': 'files', '💧': 'droplet', '🎡': 'wheel', '⏱': 'stopwatch', '⏱️': 'stopwatch', '🔓': 'lock-open',
       '↗': 'external-link', '➕': 'plus', '🔐': 'lock', '⏹': 'player-stop', '🗑️': 'trash', '🗑': 'trash', '🕒': 'clock', '🔊': 'volume',
       '🍅': 'clock-play', '☕': 'coffee', '🌴': 'beach', '⏭': 'player-skip-forward', '😂': 'mood-happy', '🔇': 'volume-off', '✒️': 'vector',
       '✒': 'vector', '🟦': 'grid-dots', '👁️': 'eye', '👁': 'eye', '🕵️': 'map-pin-off', '🕵': 'map-pin-off', '🗂️': 'layout-grid', '🗂': 'layout-grid',
       '🔣': 'typography', '⏪': 'player-track-prev', '🎞️': 'gif', '🎞': 'gif', '#️⃣': 'hash', '📝': 'align-left', 'ℹ️': 'info-circle', 'ℹ': 'info-circle',
       '🔍': 'search', '🔎': 'search', '⏰': 'alarm', '🔒': 'lock', '🌐': 'world', '📂': 'folder-open', '➡️': 'arrow-right', '🎬': 'video', '📈': 'chart-line',
       '🔈': 'volume-2', '🎧': 'headphones', '📥': 'download', '💾': 'device-floppy', '🧹': 'eraser', '♻️': 'recycle', '🔁': 'repeat', '⏳': 'hourglass',
       '✅': 'check', '❌': 'x', '⚙️': 'settings', '🖨️': 'printer', '🖨': 'printer', '🎯': 'target', '📊': 'chart-bar', '🧮': 'calculator'}
_EMO_RE = re.compile('(>)(\\s*)(' + '|'.join(sorted(map(re.escape, EMO), key=len, reverse=True)) + ')\ufe0f?\\s+')
def deemoji(html):
    parts = re.split(r'(<script.*?</script>)', html, flags=re.S)
    return ''.join(x if x.startswith('<script') else _EMO_RE.sub(lambda m: m.group(1) + m.group(2) + ico(EMO[m.group(3)]) + ' ', x) for x in parts)

def ico(name, cls=''):
    USED_ICONS.add(name)
    return f'<svg class="i{(" " + cls) if cls else ""}" aria-hidden="true"><use href="/assets/icons.svg?v={VERSION}#i-{name}"/></svg>'
def write_sprite(dst):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" style="display:none">']
    for n in sorted(USED_ICONS):
        src = open(os.path.join(ICON_DIR, n + '.svg'), encoding='utf-8').read()
        body = re.sub(r'<path stroke="none" d="M0 0h24v24H0z" fill="none" ?/>', '', re.search(r'<svg[^>]*>(.*)</svg>', src, re.S).group(1))
        body = re.sub(r'\s+', ' ', body).strip()
        out.append(f'<symbol id="i-{n}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{body}</g></symbol>')
    out.append('</svg>')
    open(dst, 'w', encoding='utf-8').write(''.join(out))

# ---------------------------------------------------------------- pixel UI
YEAR_FROM = int(CFG['site'].get('year_from') or datetime.date.today().year)
POPULAR = list(CFG['tools'].get('popular') or [])
def px(name, size=16, cls=''):
    return (f'<svg class="px{(" " + cls) if cls else ""}" width="{size}" height="{size}" viewBox="0 0 32 32" aria-hidden="true">'
            f'<use href="/assets/pixel-icons.svg?v={VERSION}#px-{name}"/></svg>')
def brand_use(sym, vb, cls):
    return f'<svg class="{cls}" viewBox="{vb}" shape-rendering="crispEdges" aria-hidden="true"><use href="/assets/brand.svg?v={VERSION}#{sym}"/></svg>'
WORDMARK_VB = '0 0 49 8'
SKY_VB = '0 0 320 64'

def sidebar(t, cur_cat=None, cur_slug=None):
    lang = t.lang
    def item(href, icon, label, extra='', active=False, badge=''):
        return (f'<a class="sb-item{" on" if active else ""}" href="{href}" data-tip="{e(label)}"{extra}>{px(icon, 18)}'
                f'<span class="sb-label">{e(label)}</span>{f"<small>{badge}</small>" if badge else ""}</a>')
    h = item(url(lang), 'home', t('ui.nav_home'), active=(cur_cat == '__home'))
    h += item(url(lang) + '#tools', 'grid', t('ui.all_tools'))
    h += f'<div class="sb-sep"><span>{e(t("ui.nav_categories"))}</span></div>'
    for c in C.CATS:
        cid = c[0]
        ps = [p for p in C.PAGES if p['cat'] == cid]
        h += item(url(lang, f'category/{cid}/'), cid, t(f'cat.{cid}.name'), active=(cur_cat == cid), badge=str(len(ps)))
        if cur_cat == cid and cur_slug:
            h += '<div class="sb-sub">' + ''.join(
                f'<a href="{url(lang, p["slug"] + "/")}"{" class=on aria-current=page" if p["slug"] == cur_slug else ""}>{e(page_texts(p, t)[0])}</a>' for p in ps) + '</div>'
    h += '<div class="sb-sep"><span></span></div>'
    if CFG.get('projects'):
        h += item(url(lang) + '#projects', 'folder', t('ui.nav_projects'))
    h += item(url(lang, 'about/'), 'user', t('ui.about'), active=(cur_cat == '__about'))
    if EMAIL:
        h += item('mailto:' + e(EMAIL), 'mail', t('ui.contact'))
    if SUPPORT_URL:
        h += item(e(SUPPORT_URL), 'coffee', t('ui.support'), extra=' target="_blank" rel="noopener"')
    return (f'<aside class="sidebar" id="sidebar" aria-label="{e(t("ui.menu"))}"><nav class="sb-nav">{h}</nav>'
            f'<button class="sb-collapse" type="button" id="sbCollapse" aria-label="{e(t("ui.sb_toggle"))}" title="{e(t("ui.sb_toggle"))}">{px("chevron-left" if LDIR[lang] == "ltr" else "chevron-right", 16, "sb-chev")}</button></aside>'
            f'<div class="sb-scrim" id="sbScrim" hidden></div>')

# ---------------------------------------------------------------- templates
GFONTS = (CFG['fonts'].get('google_css2') or '').strip()   # opt-in only: e.g. "family=Inter:wght@400;600"
def social_links():
    out = ''
    for k, v in CFG['social'].items():
        if v: out += f'<a href="{e(v)}" target="_blank" rel="noopener me">{e(k.capitalize() if k != "x" else "X")}</a>'
    return out
def logo_img(cls, size):
    return f'<img class="{cls}" src="{BRAND["logo"]}" width="{size}" height="{size}" alt="">'
def wordmark_html(cls):
    mode = CFG['brand'].get('wordmark', 'auto')
    if mode in ('auto', 'pixel') and BA.can_wordmark(SITE):
        return brand_use('wordmark', WORDMARK_VB, cls)
    return f'<span class="{cls} wm-text">{e(SITE)}</span>'
def alternates(path_no_prefix):
    out = ''.join(f'<link rel="alternate" hreflang="{c}" href="{DOMAIN}{url(c, path_no_prefix)}">' for c, _, _ in LANGS)
    return out + f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{url(DEFAULT_LANG, path_no_prefix)}">'

def head(t, title, desc, path, extra='', noindex=False, cur_cat=None, cur_slug=None):
    lang = t.lang
    return f'''<!doctype html>
<html lang="{lang}" dir="{LDIR[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{DOMAIN}{url(lang, path)}">
{alternates(path) if not noindex else ''}{'<meta name="robots" content="noindex">' if noindex or not CFG['seo'].get('indexable', True) else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{DOMAIN}{url(lang, path)}"><meta property="og:locale" content="{OG_LOCALE[lang]}">
{f'<meta property="og:image" content="{DOMAIN}{BRAND["og"]}">' if BRAND.get("og") else ''}<meta name="twitter:card" content="summary_large_image">{f'<meta name="twitter:site" content="{e(CFG["seo"]["twitter"])}">' if CFG["seo"].get("twitter") else ''}
<meta name="theme-color" content="{CFG['colors']['background']}" media="(prefers-color-scheme: light)"><meta name="theme-color" content="{THEME_DARK_BG}" media="(prefers-color-scheme: dark)">
<script>try{{var d=document.documentElement,t=localStorage.getItem("in3theme"),b=localStorage.getItem("in3sb");if(t)d.dataset.theme=t;if(b)d.dataset.sb=b}}catch(e){{}}</script>
{ICON_LINKS}
<link rel="manifest" href="/manifest.webmanifest">
{f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?{e(GFONTS)}&display=swap" rel="stylesheet">' if GFONTS else ''}
<link rel="stylesheet" href="/assets/style.css?v={VERSION}"><link rel="stylesheet" href="/assets/theme.css?v={VERSION}">
<script>window.LANG="{lang}";window.LPRE="{prefix(lang)}";window.DEFLANG="{DEFAULT_LANG}";window.UI={json.dumps({k[3:]: t(k) for k in EN if k.startswith('ui.') and k[3:] in C.UI_JS}, ensure_ascii=False)};</script>
<script src="/assets/app.js?v={VERSION}"></script>
{extra}
</head>
<body class="lang-{lang}">
<a class="skip" href="#main">↓</a>
<header class="site-header"><div class="hwrap">
  <button class="icon-btn sb-open" type="button" id="sbOpen" aria-label="{e(t('ui.menu'))}" aria-controls="sidebar">{px('menu', 18)}</button>
  <a class="logo" href="{url(lang)}" aria-label="{e(SITE)}">{logo_img('logo-av', 36)}<span class="wm-wrap">{wordmark_html('wm')}</span></a>
  <div class="hdr-tools">
    <a class="icon-btn" href="{url(lang)}#q" aria-label="{e(t('ui.search_btn'))}" title="{e(t('ui.search_btn'))}">{px('search', 18)}</a>
    <button class="icon-btn theme-btn" type="button" id="themeBtn" aria-label="{e(t('ui.theme'))}" title="{e(t('ui.theme'))}">{px('moon', 18, 'i-moon')}{px('sun', 18, 'i-sun')}</button>
    <label class="lang-pick" title="Language">{px('globe', 16)}<select id="langSel" aria-label="Language">{''.join(f'<option value="{c}"{" selected" if c==lang else ""}>{n}</option>' for c, n, _ in LANGS)}</select></label>
  </div>
</div></header>
<div class="shell">{sidebar(t, cur_cat, cur_slug)}<div class="page" id="main">
'''

def foot(t, n):
    return f'''
<footer class="site-footer"><div class="wrap">
  <div>© {YEAR_FROM}{('–' + str(datetime.date.today().year)) if datetime.date.today().year > YEAR_FROM else ''} {e(SITE)} — {e(CFG['footer'].get('text') or t('ui.footer', n=n))}</div>
  <nav><a href="{url(t.lang, 'about/')}">{e(t('ui.about'))}</a>{f'<a href="mailto:{e(EMAIL)}">{px("mail", 16)} {e(EMAIL)}</a>' if EMAIL else ''}{f'<a href="{e(SUPPORT_URL)}" target="_blank" rel="noopener">{px("coffee", 16)} {e(t("ui.support"))}</a>' if SUPPORT_URL else ''}{''.join(f'<a href="{e(l["url"])}"{" target=_blank rel=noopener" if l["url"].startswith("http") else ""}>{e(l.get("label") or l["url"])}</a>' for l in CFG['footer'].get('links') or [])}{social_links()}</nav>
</div>{brand_use('sky', SKY_VB, 'skyline') if CFG['brand'].get('footer_art') != 'none' else ''}</footer>
</div></div>
{f'<script data-name="BMC-Widget" data-cfasync="false" src="https://cdnjs.buymeacoffee.com/1.0.0/widget.prod.min.js" data-id="{e(BMC_ID)}" data-description="Support" data-message="" data-color="{CFG["colors"]["primary"]}" data-position="Right" data-x_margin="18" data-y_margin="18"></script>' if BMC_ID else ''}
</body></html>'''

def rebrand(html_):
    """Engines carry sample values/filenames from the original site; swap them for this site's identity."""
    return html_.replace('https://in3ctor.com', DOMAIN).replace('in3ctor.com', HOST).replace('in3ctor', SLUG)

def card(p, t):
    name, desc = page_texts(p, t)
    en_name, _ = page_texts(p, TR['en']) if t.lang != 'en' and 'en' in TR else (name, desc)
    s = ' '.join([name, desc, en_name, p['slug'].replace('-', ' '), p.get('kw', '')])
    acc = ENG[p['engine']].get('accept', '')
    return (f'<a class="card tool-card c-{p["cat"]}" href="{url(t.lang, p["slug"] + "/")}" data-cat="{p["cat"]}" data-accept="{acc}" data-s="{e(s)}">'
            f'<span class="ic">{ico(IC.icon_for(p))}</span><span><h3>{e(name)}</h3><p>{e(desc)}</p></span></a>')

def render_engine(p, t):
    eng = ENG[p['engine']]; en = p['engine']
    def sub(m):
        k = m.group(1)
        return e(t(k if '.' in k else f'{en}.{k}'))
    body = eng['body']
    # substitute placeholders outside <script> only
    parts = re.split(r'(<script>.*?</script>)', body, flags=re.S)
    body = ''.join(x if x.startswith('<script>') else re.sub(r'\{\{([\w.]+)\}\}', sub, x) for x in parts)
    keys = {k.split('.', 1)[1]: t(k) for k in EN if k.startswith(en + '.')}
    params = dict(eng.get('params', {})); params.update(p.get('params', {})); params['slug'] = p['slug']
    libs = ''.join(f'<script src="/assets/lib/{LIBS[l]}?v={VERSION}"></script>' for l in eng.get('libs', []))
    inject = f'<script>window.L={json.dumps(keys, ensure_ascii=False)};window.P={json.dumps(params, ensure_ascii=False)};</script>{libs}'
    body = re.sub(r'<div class="big">([^<]+)</div>', lambda m: f'<div class="big">{ico(DROP_ICONS.get(m.group(1).strip(), "upload"))}</div>', body)
    return inject + '\n' + body

def hero_art(lang, cats):
    if BRAND.get('hero'):
        src, (w, h) = BRAND['hero']
        return f'<img src="{src}" width="{w}" height="{h}" alt="" fetchpriority="high">'
    tiles = ''.join(f'<a class="ha-tile c-{c[0]}" href="{url(lang, f"category/{c[0]}/")}" tabindex="-1" aria-hidden="true">{px(c[0], 44)}</a>' for c in cats[:9])
    return f'<div class="hero-tiles">{tiles}</div>'

def projects_html(lang, bare=False):
    P = CFG.get('projects') or []
    if not P: return ''
    def pdesc(p): return p.get(f'description_{lang}') or p.get('description') or ''
    cards = ''.join(f'<a class="proj" href="{e(p["url"])}" target="_blank" rel="noopener"><span class="proj-ic">{px(p.get("icon") or "tools", 28)}</span>'
                    f'<span><b>{e(p.get(f"name_{lang}") or p["name"])}</b><small>{e(pdesc(p))}</small></span><span class="cc-go">{px("external", 14)}</span></a>' for p in P)
    if bare: return cards
    return f'<section class="blk" id="projects"><h2 class="blk-title">{px("folder", 24)}{e(TR[lang]("ui.projects"))}</h2>{cards}</section>'

def build():
    global ENG, TR
    ENG = load_engines(); register_catalog_strings()
    pages = C.PAGES
    if CFG['tools']['categories'] != 'all':
        keep = set(CFG['tools']['categories'])
        pages = [p for p in pages if p['cat'] in keep]
        C.PAGES[:] = pages                                   # sidebar/related links read these
        C.CATS[:] = [c for c in C.CATS if c[0] in keep]
    seen = set()
    for p in pages:
        if p['slug'] in seen: sys.exit('duplicate slug ' + p['slug'])
        seen.add(p['slug'])
        if p['engine'] not in ENG: sys.exit(f"page {p['slug']} uses missing engine {p['engine']}")
        if p['cat'] not in [c[0] for c in C.CATS]: sys.exit(f"bad cat in {p['slug']}")
    n = len(pages)
    global SAME
    SAME = {}
    for k, v in EN.items(): SAME.setdefault(v, []).append(k)
    TR = {c: Tr(c) for c, _, _ in LANGS}
    if 'en' not in TR: TR['en'] = Tr('en')
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    if not any('ffmpeg' in ENG[p['engine']]['body'] for p in pages):   # no audio/video tools enabled: skip the 32 MB GPL ffmpeg core
        shutil.rmtree(os.path.join(OUT, 'assets', 'lib', 'ffmpeg'), ignore_errors=True)
    global BRAND, ICON_LINKS, THEME_DARK_BG
    faces = BK.copy_fonts(CFG, os.path.join(OUT, 'assets'))
    open(os.path.join(OUT, 'assets', 'theme.css'), 'w', encoding='utf-8').write(BK.theme_css(CFG, faces))
    THEME_DARK_BG = BK.palette(CFG['colors'])[1]['--paper']
    BRAND = BK.write_brand(CFG, os.path.join(OUT, 'assets'))
    ICON_LINKS = ''
    if BRAND.get('favicon_svg'): ICON_LINKS += f'<link rel="icon" href="{BRAND["favicon_svg"]}" type="image/svg+xml">'
    if BRAND.get('favicon_raw'): ICON_LINKS += f'<link rel="icon" href="{BRAND["favicon_raw"][0]}" type="{BRAND["favicon_raw"][1]}">'
    if BRAND.get('favicon_png'): ICON_LINKS += f'<link rel="icon" href="/assets/favicon.png" type="image/png" sizes="64x64"><link rel="icon" href="{BRAND["favicon_png"]}" type="image/png" sizes="32x32">'
    if BRAND.get('apple'): ICON_LINKS += f'<link rel="apple-touch-icon" href="{BRAND["apple"]}">'
    USED_ICONS.update(EMO.values())
    _aj = os.path.join(OUT, 'assets', 'app.js'); _s = open(_aj, encoding='utf-8').read()
    open(_aj, 'w', encoding='utf-8').write(_s.replace('{}/*EMO*/', json.dumps(EMO, ensure_ascii=False)).replace('__ICONV__', VERSION))
    urls = []

    def write(lang, path, content):
        d = os.path.join(OUT, prefix(lang).lstrip('/'), path)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(rebrand(deemoji(content)))
        urls.append((lang, path))

    for lang, _, _ in LANGS:
        t = TR[lang]
        cats = [c for c in C.CATS if any(p['cat'] == c[0] for p in pages)]
        # ---- tool pages
        for p in pages:
            name, desc = page_texts(p, t)
            eng = ENG[p['engine']]
            path = p['slug'] + '/'
            title = t('ui.title_tool', name=name, site=SITE)
            ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc, "url": DOMAIN + url(lang, path),
                  "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": lang,
                  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
            faq = [(t('ui.faq_privacy_q'), t('ui.faq_privacy_a')), (t('ui.faq_free_q'), t('ui.faq_free_a')), (t('ui.faq_device_q'), t('ui.faq_device_a'))]
            fld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
            crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITE, "item": DOMAIN + url(lang)},
                {"@type": "ListItem", "position": 2, "name": t(f"cat.{p['cat']}.name"), "item": DOMAIN + url(lang, f"category/{p['cat']}/")},
                {"@type": "ListItem", "position": 3, "name": name}]}
            extra = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld, fld, crumbs))
            howto = eng.get('howto', 'file')
            steps = ''.join(f'<li>{e(t(f"ui.howto_{howto}_{i}"))}</li>' for i in (1, 2, 3))
            related = [x for x in pages if x['cat'] == p['cat'] and x['slug'] != p['slug'] and x['engine'] == p['engine']][:4]
            related += [x for x in pages if x['cat'] == p['cat'] and x['slug'] != p['slug'] and x not in related][:8 - len(related)]
            privacy = t('ui.privacy_net') if eng.get('network') else t('ui.privacy')
            page = head(t, title, desc, path, extra, cur_cat=p['cat'], cur_slug=p['slug']) + f'''
<main class="wrap">
  <div class="crumbs"><a href="{url(lang)}">{SITE}</a><span class="sep">/</span><a href="{url(lang, f"category/{p['cat']}/")}">{e(t(f"cat.{p['cat']}.name"))}</a></div>
  <div class="tool-head c-{p['cat']}"><span class="ic">{ico(IC.icon_for(p))}</span><h1>{e(name)}</h1></div>
  <p class="tool-desc">{e(desc)}</p>
  <div class="tool" data-engine="{p['engine']}">
{render_engine(p, t)}
  <p class="privacy">{ico('world' if eng.get('network') else 'lock')} {e(privacy)}</p>
  </div>
</main>
<section class="wrap content">
  <h2>{e(t('ui.howto_title', name=name))}</h2><ol>{steps}</ol>
  <h2>{e(t('ui.faq_title'))}</h2>
  <div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}</div>
  <h2>{e(t('ui.related'))}</h2><div class="grid">{''.join(card(r, t) for r in related)}</div>
</section>''' + foot(t, n)
            write(lang, path, page)

        # ---- home
        ncats = len(cats)
        catcards = ''.join(
            f'<a class="cat-card c-{c[0]}" href="{url(lang, f"category/{c[0]}/")}"><span class="cc-ic">{px(c[0], 28)}</span>'
            f'<span class="cc-txt"><b>{e(t(f"cat.{c[0]}.name"))}</b><small>{e(t("ui.n_tools", n=sum(1 for p in pages if p["cat"] == c[0])))}</small></span>'
            f'<span class="cc-go">{px("arrow-right" if LDIR[lang] == "ltr" else "arrow-left", 14)}</span></a>' for c in cats)
        pop = ''.join(card(p, t) for s_ in POPULAR for p in pages if p['slug'] == s_)
        sections = ''
        for c in cats:
            ps = [p for p in pages if p['cat'] == c[0]]
            sections += (f'<section class="cat-section c-{c[0]}" id="{c[0]}"><h2 class="section-title">{px(c[0], 24)}<a href="{url(lang, f"category/{c[0]}/")}">{e(t(f"cat.{c[0]}.name"))}</a>'
                         f'<small>{len(ps)}</small></h2><div class="grid">{"".join(card(p, t) for p in ps)}</div></section>')
        ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": DOMAIN + url(lang), "inLanguage": lang,
              "potentialAction": {"@type": "SearchAction", "target": DOMAIN + url(lang) + "?q={q}", "query-input": "required name=q"}}
        chip = lambda ic, k: f'<li>{px(ic, 18)}{e(t(k))}</li>'
        stat = lambda ic, v, k: f'<div class="stat-i">{px(ic, 28)}<div><b>{v}</b><span>{e(t(k))}</span></div></div>'
        home = head(t, t('ui.home_title', n=n, site=SITE), (CFG['site'].get(f'description_{lang}') or CFG['site'].get('description') or t('ui.home_desc', n=n)), '', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>', cur_cat='__home') + f'''
<main class="wrap home">
  <section class="hero"><div class="hero-txt">
    <div class="hero-wm">{wordmark_html('wm-big')}</div>
    <h1>{e(t('ui.hero_h1b'))}</h1>
    <ul class="chips">{chip('bolt', 'ui.chip_fast')}{chip('shield', 'ui.chip_safe')}{chip('box', 'ui.chip_noinstall')}{chip('lock', 'ui.chip_private')}</ul>
    <form class="search" role="search" onsubmit="return false"><input id="q" type="search" placeholder="{e(t('ui.search_ph2'))}" autocomplete="off" aria-label="{e(t('ui.search_btn'))}"><button class="search-go" type="button" aria-label="{e(t('ui.search_btn'))}">{px('search', 20)}</button></form>
  </div><div class="hero-art">{hero_art(lang, cats)}</div></section>
  <section class="stats" aria-label="{e(SITE)}">{stat('grid', n, 'ui.stat_tools')}{stat('layers', ncats, 'ui.stat_cats')}{stat('users', 0, 'ui.stat_signup')}{stat('shield', '100%', 'ui.stat_private')}</section>
  <section class="blk"><h2 class="blk-title">{px('grid', 24)}{e(t('ui.browse_cats'))}</h2><div class="cat-grid">{catcards}</div></section>
  <section class="blk"><h2 class="blk-title">{px('fire', 24)}{e(t('ui.popular'))}</h2><div class="grid">{pop}</div></section>
  <div class="drop uni" id="uni"><input type="file" multiple><div class="big">{px("upload", 24)}</div><div><strong>{e(t('ui.uni_title'))}</strong><span>{e(t('ui.uni_sub'))}</span></div></div>
  <div id="uniRes" class="uni-res" hidden><p><b id="uniName"></b> — {e(t('ui.uni_pick'))}</p><div class="grid" id="uniGrid"></div></div>
  <section id="recent" class="recent" hidden><h2 class="section-title">{px('star', 24)}{e(t('ui.favorites'))}</h2><div class="grid" id="favGrid"></div></section>
  <div id="tools">{sections}</div>
  <p class="empty">{e(t('ui.no_results'))}</p>
  {projects_html(lang)}
</main>''' + foot(t, n)
        write(lang, '', home)

        # ---- categories
        for c in cats:
            ps = [p for p in pages if p['cat'] == c[0]]
            path = f'category/{c[0]}/'
            cname = t(f'cat.{c[0]}.name')
            pg = head(t, t('ui.cat_title', cat=cname, site=SITE), t(f'cat.{c[0]}.desc'), path, cur_cat=c[0]) + f'''
<main class="wrap">
  <div class="crumbs"><a href="{url(lang)}">{SITE}</a><span class="sep">/</span>{e(cname)}</div>
  <div class="tool-head c-{c[0]}"><span class="ic px-ic">{px(c[0], 28)}</span><h1>{e(t('ui.cat_h1', cat=cname))}</h1></div>
  <p class="tool-desc">{e(t(f'cat.{c[0]}.desc'))} — {e(t('ui.n_tools', n=len(ps)))}</p>
  <div class="grid">{''.join(card(p, t) for p in ps)}</div>
</main>''' + foot(t, n)
            write(lang, path, pg)

        # ---- about (neutral; owner text comes from config "about")
        AB = CFG['about']; intro = AB.get(f'intro_{lang}') or AB.get('intro') or ''
        P_ = lambda k: f'<p>{e(t(k))}</p>'
        ld_about = {"@context": "https://schema.org", "@type": "AboutPage", "name": t('ui.ab_title'), "url": DOMAIN + url(lang, 'about/'), "inLanguage": lang,
                    "isPartOf": {"@type": "WebSite", "name": SITE, "url": DOMAIN + url(lang)}}
        ab_proj = (f'<h2 id="projects">{px("folder", 24)}{e(t("ui.projects"))}</h2>' + projects_html(lang, bare=True)) if CFG.get('projects') else ''
        ab_contact = (f'<h2>{px("mail", 24)}{e(t("ui.ab_h_ideas"))}</h2>{P_("ui.ab_ideas1")}<p><a class="btn" href="mailto:{e(EMAIL)}">{px("mail", 16)} {e(EMAIL)}</a></p>') if EMAIL else ''
        ab_support = (f'<h2>{px("coffee", 24)}{e(t("ui.ab_h_support"))}</h2>{P_("ui.ab_support2")}<p><a class="btn ghost" href="{e(SUPPORT_URL)}" target="_blank" rel="noopener">{px("coffee", 16)} {e(CONTACT.get("support_label") or t("ui.support"))}</a></p>') if SUPPORT_URL else ''
        ab_owner = f'<p class="ab-sign"><b>{e(AB.get("owner"))}</b></p>' if AB.get('owner') else ''
        ab_intro = ''.join(f'<p>{e(x)}</p>' for x in intro.split('\n\n') if x.strip())
        ab_logo = logo_img('ab-av', 168).replace(' alt=""', f' alt="{e(SITE)}"')
        about = head(t, t('ui.ab_title') + ' | ' + SITE, t('ui.ab_tag') + ' ' + t('ui.ab_p3'), 'about/', f'<script type="application/ld+json">{json.dumps(ld_about, ensure_ascii=False)}</script>', cur_cat='__about') + f'''
<main class="wrap about">
  <header class="ab-head">{ab_logo}
    <div><h1>{e(t('ui.ab_title'))}</h1><p class="ab-tag">{e(t('ui.ab_tag'))}</p></div></header>
  <div class="ab-body">
  {ab_intro}{P_('ui.ab_p3')}
  <h2>{px('bolt', 24)}{e(t('ui.ab_h_idea'))}</h2>{P_('ui.ab_idea1')}
  <h2>{px('lock', 24)}{e(t('ui.ab_h_priv'))}</h2>{P_('ui.ab_priv')}
  <ul class="ticks"><li>{px('check', 16)}{e(t('ui.ab_l1'))}</li><li>{px('check', 16)}{e(t('ui.ab_l2'))}</li><li>{px('check', 16)}{e(t('ui.ab_l3'))}</li><li>{px('check', 16)}{e(t('ui.ab_l4'))}</li></ul>
  {ab_proj}{ab_contact}{ab_support}{ab_owner}
  </div>
</main>''' + foot(t, n)
        write(lang, 'about/', about)

    # ---- 404 (English shell + language links)
    t = TR[DEFAULT_LANG]
    nf = head(t, '404 | ' + SITE, '404', '404.html', noindex=True) + f'''
<main class="wrap" style="text-align:center;padding:80px 0"><h1>404</h1><p class="muted">This page does not exist.</p><a class="btn" href="/">{e(t('ui.nav_home'))}</a></main>''' + foot(t, n)
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    urls[:] = [u for u in urls if u[1] != '404.html']

    # ---- sitemap (with hreflang), robots, manifest
    today = datetime.date.today().isoformat()
    by_path = {}
    for lang, path in urls: by_path.setdefault(path, []).append(lang)
    xs = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path, langs in by_path.items():
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{DOMAIN}{url(l, path)}"/>' for l in langs)
        for l in langs:
            xs.append(f'<url><loc>{DOMAIN}{url(l, path)}</loc><lastmod>{today}</lastmod>{alts}</url>')
    xs.append('</urlset>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(xs))
    write_sprite(os.path.join(OUT, 'assets', 'icons.svg'))
    open(os.path.join(OUT, 'assets', 'pixel-icons.svg'), 'w', encoding='utf-8').write(PX.sprite())
    _wsvg = BA.wordmark(SITE if BA.can_wordmark(SITE) else 'IN3CTOR'); WVB = re.search(r'viewBox="([^"]+)"', _wsvg).group(1)
    _wm = re.search(r'<svg[^>]*>(.*)</svg>', _wsvg, re.S).group(1); _sk = re.search(r'<svg[^>]*>(.*)</svg>', BA.towers(landmark=CFG['brand'].get('footer_art') == 'kuwait'), re.S).group(1)
    open(os.path.join(OUT, 'assets', 'brand.svg'), 'w', encoding='utf-8').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none"><symbol id="wordmark" viewBox="{WVB}">{_wm}</symbol><symbol id="sky" viewBox="{SKY_VB}" preserveAspectRatio="xMidYMax slice">{_sk}</symbol></svg>')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n' if CFG['seo'].get('indexable', True) else 'User-agent: *\nDisallow: /\n')
    man = {"name": f"{SITE} — {CFG['site'].get('tagline') or 'free online tools'}", "short_name": SITE, "start_url": "/", "display": "standalone",
           "background_color": CFG['colors']['background'], "theme_color": CFG['colors']['primary'],
           "icons": [{"src": u_, "sizes": s_, "type": "image/png"} for u_, s_ in BRAND.get('icons', [])] or [{"src": BRAND.get('favicon_svg', BRAND['logo']), "sizes": "any", "type": "image/svg+xml"}]}
    open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False))

    # search index for cross-language JS search on tool pages (optional)
    print(f'engines: {len(ENG)}  pages: {n}  langs: {len(LANGS)}  urls: {len(urls)}')
    for c, _, _ in LANGS:
        if c != 'en' and TR[c].missing: print(f'  {c}: missing {len(TR[c].missing)} / {len(EN)} strings')

if __name__ == '__main__':
    build()
