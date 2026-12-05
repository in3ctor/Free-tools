"""Site settings: config/default.json + config/site.json (yours), merged and validated.

config/site.json and config/brand/ are never touched by updates (they are git-ignored),
so your name, domain, colours, logo and links survive `python3 in3ctor.py update`.
"""
import json, os, re, copy

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.environ.get('IN3CTOR_CONFIG_DIR') or os.path.join(ROOT, 'config')
DEFAULT_FILE = os.path.join(ROOT, 'defaults.json')
USER_FILE = os.path.join(CONFIG_DIR, 'site.json')
BRAND_DIR = os.path.join(CONFIG_DIR, 'brand')

LANG_CODES = ['en', 'ar', 'fr', 'es', 'tr', 'id', 'de', 'pt', 'ru', 'hi', 'ur', 'fa']
CATEGORY_IDS = ['qr', 'images', 'pdf', 'text', 'dev', 'convert', 'calc', 'security', 'design', 'media', 'utilities', 'social', 'language']
METHODS = ['local', 'docker', 'compose', 'linux-nginx', 'linux-service']
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.svg', '.ico')


class ConfigError(Exception):
    pass


def _merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if k.startswith('_'):
            continue
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_user():
    if not os.path.exists(USER_FILE):
        return {}
    try:
        return json.load(open(USER_FILE, encoding='utf-8'))
    except Exception as ex:
        raise ConfigError(f'{USER_FILE} is not valid JSON: {ex}')


def prune(data, base=None):
    """Drop values equal to defaults.json so future default improvements still reach you."""
    if base is None:
        base = json.load(open(DEFAULT_FILE, encoding='utf-8'))
    out = {}
    for k, v in data.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            sub = prune(v, base[k])
            if sub: out[k] = sub
        elif k not in base or base[k] != v:
            out[k] = v
    return out


def save_user(data):
    data = prune(data)
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp = USER_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, USER_FILE)


def resolve_path(p):
    """Brand file paths may be absolute, relative to config/, or relative to config/brand/."""
    if not p:
        return ''
    p = os.path.expanduser(p)
    for cand in (p, os.path.join(CONFIG_DIR, p), os.path.join(BRAND_DIR, p), os.path.join(ROOT, p)):
        if os.path.isfile(cand):
            return os.path.abspath(cand)
    return ''


# ------------------------------------------------------------------ validators (also used by the installer)
def valid_name(v):
    v = (v or '').strip()
    if not v or len(v) > 40:
        return 'Use 1 to 40 characters.'
    if re.search(r'[<>"`{}]', v):
        return 'Avoid the characters < > " ` { }.'
    return ''


def norm_domain(v):
    v = (v or '').strip().rstrip('/')
    if v and not re.match(r'^https?://', v):
        v = ('http://' if v.startswith(('localhost', '127.')) else 'https://') + v
    return v


def valid_domain(v):
    v = norm_domain(v)
    if not re.match(r'^https?://[A-Za-z0-9.-]+(:\d{1,5})?(/[A-Za-z0-9._~/-]*)?$', v or ''):
        return 'Use a domain like example.com or https://tools.example.com'
    if re.match(r'^https?://[^/]+/.+', v):
        return 'The site must live at the root of the domain (no path after the domain).'
    return ''


def valid_hex(v):
    return '' if HEX.match((v or '').strip()) else 'Use a 6-digit hex colour like #2F5D8C.'


def valid_port(v):
    try:
        n = int(str(v).strip())
    except ValueError:
        return 'Use a number between 1 and 65535.'
    return '' if 1 <= n <= 65535 else 'Use a number between 1 and 65535.'


def valid_image(v, allow_empty=True):
    v = (v or '').strip()
    if not v:
        return '' if allow_empty else 'A file is required.'
    if not v.lower().endswith(IMG_EXT):
        return 'Use a PNG, JPG, WEBP, SVG or ICO file.'
    return '' if resolve_path(v) else f'File not found: {v}'


def valid_email(v):
    v = (v or '').strip()
    return '' if not v or re.match(r'^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$', v) else 'That does not look like an email address.'


def valid_url(v):
    v = (v or '').strip()
    return '' if not v or re.match(r'^(https?://|mailto:)[^\s<>"]+$', v) else 'Use a full link that starts with https://'


def validate(cfg):
    errs = []
    def chk(path, msg):
        if msg:
            errs.append(f'{path}: {msg}')
    chk('site.name', valid_name(cfg['site']['name']))
    chk('site.domain', valid_domain(cfg['site']['domain']))
    for k, v in cfg['colors'].items():
        chk(f'colors.{k}', valid_hex(v))
    for k in ('logo', 'favicon', 'og_image', 'hero_image'):
        chk(f'brand.{k}', valid_image(cfg['brand'].get(k)))
    if cfg['brand'].get('footer_art') not in ('city', 'kuwait', 'none'):
        errs.append('brand.footer_art: use "city", "kuwait" or "none".')
    L = cfg['languages']
    if L['default'] not in LANG_CODES:
        errs.append(f'languages.default: use one of {", ".join(LANG_CODES)}.')
    if L['enabled'] != 'all':
        bad = [x for x in L['enabled'] if x not in LANG_CODES]
        if bad or not isinstance(L['enabled'], list):
            errs.append(f'languages.enabled: unknown codes {bad}.')
        elif L['default'] not in L['enabled']:
            errs.append('languages.enabled must include languages.default.')
    cats = cfg['tools']['categories']
    if cats != 'all':
        if not isinstance(cats, list) or not cats or [c for c in cats if c not in CATEGORY_IDS]:
            errs.append(f'tools.categories: "all" or a list from {", ".join(CATEGORY_IDS)}.')
    chk('contact.email', valid_email(cfg['contact'].get('email')))
    chk('contact.support_url', valid_url(cfg['contact'].get('support_url')))
    for k, v in cfg['social'].items():
        chk(f'social.{k}', valid_url(v))
    for i, l in enumerate(cfg['footer'].get('links') or []):
        chk(f'footer.links[{i}].url', valid_url(l.get('url')))
    for i, p in enumerate(cfg.get('projects') or []):
        chk(f'projects[{i}].url', valid_url(p.get('url')))
    chk('server.port', valid_port(cfg['server']['port']))
    if cfg['server'].get('method') not in METHODS:
        errs.append(f'server.method: use one of {", ".join(METHODS)}.')
    for f in cfg['fonts'].get('files') or []:
        if not resolve_path(f.get('file', '')):
            errs.append(f'fonts.files: file not found: {f.get("file")}')
    if errs:
        raise ConfigError('Invalid settings:\n  - ' + '\n  - '.join(errs))
    return cfg


def load(validate_it=True):
    base = json.load(open(DEFAULT_FILE, encoding='utf-8'))
    cfg = _merge(base, load_user())
    cfg['site']['domain'] = norm_domain(cfg['site']['domain'])
    if validate_it:
        validate(cfg)
    return cfg
