"""Turns settings into brand files: theme.css, logo, favicons, share image (og.png).

Everything is generated at build time into dist/, from config/site.json and config/brand/.
Pillow is used for raster images; without it the site still builds with SVG icons only.
"""
import os, re, shutil, colorsys
import pixel_icons as PX
import brand_art as BA
import siteconfig as SC

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None


# ------------------------------------------------------------------ colour helpers
def _rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _hex(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    """t=0 -> a, t=1 -> b"""
    A, B = _rgb(a), _rgb(b)
    return _hex(tuple(A[i] + (B[i] - A[i]) * t for i in range(3)))


def lum(h):
    def ch(v):
        v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = _rgb(h); return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)


def tone(h, l):
    """Same hue/saturation, new lightness (0..1)."""
    r, g, b = (v / 255 for v in _rgb(h)); hh, _, s = colorsys.rgb_to_hls(r, g, b)
    return _hex(tuple(v * 255 for v in colorsys.hls_to_rgb(hh, l, min(s, .55))))


def rgba(h, a):
    r, g, b = _rgb(h); return f'rgba({r},{g},{b},{a})'


def palette(c):
    bg, light, accent, primary, dark = (c[k] for k in ('background', 'light', 'accent', 'primary', 'dark'))
    white = '#FFFFFF'
    L = {
        '--c-bg': bg, '--c-pist-l': light, '--c-pist': accent, '--c-green': primary, '--c-dark': dark,
        '--paper': bg, '--surface': mix(bg, white, .65), '--sunk': mix(bg, dark, .05), '--line': mix(bg, dark, .13), '--line-2': mix(bg, dark, .24),
        '--ink': dark, '--ink-2': mix(dark, primary, .35), '--muted': mix(dark, bg, .42),
        '--jade': primary, '--jade-2': dark, '--mint': accent, '--jade-soft': light, '--sage': accent,
        '--edge': dark, '--hard': f'3px 3px 0 {dark}', '--hard-s': f'2px 2px 0 {dark}',
        '--lift': f'0 1px 0 {rgba(dark, .05)},0 8px 20px -14px {rgba(dark, .3)}',
        '--px-o': dark, '--px-p': accent, '--px-l': light, '--px-w': mix(bg, white, .65), '--px-g': primary,
        '--px-s': mix(accent, light, .5), '--px-sun': mix('#F2D98A', bg, .35), '--px-b': mix(accent, light, .45),
    }
    dpaper = tone(dark, .075); dsurf = tone(dark, .10); dsunk = tone(dark, .13)
    D = {
        '--paper': dpaper, '--surface': dsurf, '--sunk': dsunk, '--line': tone(dark, .19), '--line-2': tone(dark, .27),
        '--ink': mix(light, white, .55), '--ink-2': mix(light, dsurf, .15), '--muted': mix(light, dsurf, .4),
        '--jade': accent, '--jade-2': mix(accent, white, .3), '--mint': accent, '--jade-soft': tone(primary, .17), '--sage': accent,
        '--edge': accent, '--hard': '3px 3px 0 #000', '--hard-s': '2px 2px 0 #000',
        '--ok': accent, '--err': '#ff7a6b', '--lift': '0 1px 0 rgba(0,0,0,.3),0 10px 30px -12px rgba(0,0,0,.6)',
        '--px-o': light, '--px-p': primary, '--px-l': tone(primary, .22), '--px-w': dsurf, '--px-g': accent,
        '--px-s': tone(primary, .2), '--px-sun': '#5c5a32', '--px-b': tone(primary, .16),
    }
    if contrast(D['--jade'], dpaper) < 4.5:
        D['--jade'] = mix(accent, white, .45)
    if contrast(L['--jade'], bg) < 4.5:
        L['--jade'] = mix(primary, dark, .4)
    return L, D


def theme_css(cfg, font_faces=''):
    L, D = palette(cfg['colors'])
    F = cfg['fonts']
    decl = lambda d: ';'.join(f'{k}:{v}' for k, v in d.items())
    css = f"""/* generated from config — edit config/site.json, not this file */
{font_faces}:root{{{decl(L)};--font:{F['body']};--mono:{F['mono']}}}
:root[dir=rtl]{{--font:{F['body_rtl']}}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{decl(D)}}}}}
:root[data-theme=dark]{{{decl(D)}}}
"""
    return css


# ------------------------------------------------------------------ fonts
def copy_fonts(cfg, out_assets):
    faces = []
    for f in cfg['fonts'].get('files') or []:
        src = SC.resolve_path(f['file'])
        name = os.path.basename(src)
        os.makedirs(os.path.join(out_assets, 'fonts'), exist_ok=True)
        shutil.copyfile(src, os.path.join(out_assets, 'fonts', name))
        fmt = {'.woff2': 'woff2', '.woff': 'woff', '.ttf': 'truetype', '.otf': 'opentype'}.get(os.path.splitext(name)[1].lower(), 'woff2')
        fam = f['family'].replace('"', '')
        faces.append(f'@font-face{{font-family:"{fam}";src:url(/assets/fonts/{name}) format("{fmt}");'
                     f'font-weight:{f.get("weight", "100 900")};font-style:{f.get("style", "normal")};font-display:swap}}\n')
    return ''.join(faces)


# ------------------------------------------------------------------ default logo (pixel icon on a tile)
def logo_grid(icon):
    rows, shadow = PX.ICONS[icon]
    g = PX._grid(rows, False)          # 16x16 cells: O P L W G S or '.'
    N = 22; T = [['.'] * N for _ in range(N)]
    for y in range(1, 20):              # tile: dark edge, light fill, hard shadow
        for x in range(1, 20):
            T[y][x] = 'O' if x in (1, 19) or y in (1, 19) else 'L'
    for y in range(2, 21):
        T[y][20] = T[y][20] if T[y][20] != '.' else 'H'
    for x in range(2, 21):
        T[20][x] = 'H'
    for y in range(16):
        for x in range(16):
            if g[y][x] != '.':
                T[y + 2][x + 2] = g[y][x]
    return T


def logo_svg(cfg):
    c = cfg['colors']
    col = {'O': c['dark'], 'P': c['accent'], 'L': c['light'], 'W': mix(c['background'], '#FFFFFF', .65), 'G': c['primary'],
           'S': mix(c['accent'], c['light'], .5), 'H': c['dark']}
    T = logo_grid(cfg['brand'].get('logo_icon') or 'tools')
    out = []
    for key in 'HLWSPGO':
        d = []
        for y, row in enumerate(T):
            x = 0
            while x < len(row):
                if row[x] == key:
                    s = x
                    while x < len(row) and row[x] == key: x += 1
                    d.append(f'M{s} {y}h{x-s}v1h-{x-s}z')
                else:
                    x += 1
        if d:
            out.append(f'<path fill="{col[key]}" d="{"".join(d)}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 22" width="256" height="256" shape-rendering="crispEdges">'
            + ''.join(out) + '</svg>')


def logo_png(cfg, size):
    c = cfg['colors']
    col = {'O': c['dark'], 'P': c['accent'], 'L': c['light'], 'W': mix(c['background'], '#FFFFFF', .65), 'G': c['primary'],
           'S': mix(c['accent'], c['light'], .5), 'H': c['dark']}
    T = logo_grid(cfg['brand'].get('logo_icon') or 'tools'); N = len(T)
    big = Image.new('RGBA', (N * 16, N * 16), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    for y, row in enumerate(T):
        for x, k in enumerate(row):
            if k != '.':
                d.rectangle([x * 16, y * 16, x * 16 + 15, y * 16 + 15], fill=col[k])
    return big.resize((size, size), Image.NEAREST if size % N == 0 else Image.LANCZOS)


def _square(img):
    img = img.convert('RGBA'); bbox = img.getbbox()
    if bbox: img = img.crop(bbox)
    w, h = img.size; s = max(w, h)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(img, ((s - w) // 2, (s - h) // 2)); return sq


def write_brand(cfg, out_assets):
    """Writes assets/brand/* and favicon/icon files. Returns dict of public URLs used by the HTML."""
    B = cfg['brand']; bdir = os.path.join(out_assets, 'brand'); os.makedirs(bdir, exist_ok=True)
    urls = {}
    logo = SC.resolve_path(B.get('logo'))
    fav = SC.resolve_path(B.get('favicon'))
    if logo and logo.lower().endswith('.svg'):
        shutil.copyfile(logo, os.path.join(bdir, 'logo.svg')); urls['logo'] = '/assets/brand/logo.svg'
        base = None
    elif logo and Image:
        base = _square(Image.open(logo))
        for s in (64, 128, 256, 512):
            base.resize((s, s), Image.LANCZOS).save(os.path.join(bdir, f'logo-{s}.webp'), quality=90)
        base.resize((256, 256), Image.LANCZOS).save(os.path.join(bdir, 'logo-256.png'))
        urls['logo'] = '/assets/brand/logo-64.webp'; urls['logo_big'] = '/assets/brand/logo-256.webp'
    elif logo:   # raster logo but no Pillow: use the file as it is (the browser scales it)
        ext = os.path.splitext(logo)[1].lower()
        shutil.copyfile(logo, os.path.join(bdir, 'logo' + ext)); urls['logo'] = '/assets/brand/logo' + ext
        if not fav: fav = logo
        base = None
    else:
        open(os.path.join(bdir, 'logo.svg'), 'w').write(logo_svg(cfg)); urls['logo'] = '/assets/brand/logo.svg'
        base = None
    urls.setdefault('logo_big', urls['logo'])
    # favicon & app icons
    icon_src = None
    if fav and fav.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) and Image:
        icon_src = _square(Image.open(fav))
    elif base is not None:
        icon_src = base
    elif fav and fav.lower().endswith('.svg'):
        shutil.copyfile(fav, os.path.join(out_assets, 'favicon.svg')); urls['favicon_svg'] = '/assets/favicon.svg'
    if fav and fav.lower().endswith('.ico'):
        shutil.copyfile(fav, os.path.join(out_assets, '..', 'favicon.ico'))
    if fav and not Image and fav.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        ext = os.path.splitext(fav)[1].lower()
        shutil.copyfile(fav, os.path.join(out_assets, 'favicon-src' + ext))
        urls['favicon_raw'] = ('/assets/favicon-src' + ext, {'.png': 'image/png', '.webp': 'image/webp'}.get(ext, 'image/jpeg'))
    if 'favicon_svg' not in urls and 'favicon_raw' not in urls and not icon_src:
        open(os.path.join(out_assets, 'favicon.svg'), 'w').write(logo_svg(cfg)); urls['favicon_svg'] = '/assets/favicon.svg'
    if Image:
        get = (lambda s: icon_src.resize((s, s), Image.LANCZOS)) if icon_src is not None else (lambda s: logo_png(cfg, s))
        for name, s in (('favicon-32.png', 32), ('favicon.png', 64), ('icon-180.png', 180), ('icon-192.png', 192), ('icon-512.png', 512)):
            get(s).save(os.path.join(out_assets, name))
        if not (fav and fav.lower().endswith('.ico')):
            get(64).save(os.path.join(out_assets, '..', 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
        urls['favicon_png'] = '/assets/favicon-32.png'; urls['apple'] = '/assets/icon-180.png'
        urls['icons'] = [('/assets/icon-192.png', '192x192'), ('/assets/icon-512.png', '512x512')]
    else:
        urls['icons'] = []
    # hero image (optional)
    hero = SC.resolve_path(B.get('hero_image'))
    if hero:
        ext = os.path.splitext(hero)[1].lower()
        if Image and ext in ('.png', '.jpg', '.jpeg', '.webp'):
            im = Image.open(hero); im.thumbnail((1000, 1000)); im.save(os.path.join(bdir, 'hero.webp'), quality=88)
            urls['hero'] = ('/assets/brand/hero.webp', im.size)
        else:
            shutil.copyfile(hero, os.path.join(bdir, 'hero' + ext)); urls['hero'] = ('/assets/brand/hero' + ext, (640, 640))
    # share image
    og = SC.resolve_path(B.get('og_image'))
    if og:
        shutil.copyfile(og, os.path.join(out_assets, 'og' + os.path.splitext(og)[1].lower()))
        urls['og'] = '/assets/og' + os.path.splitext(og)[1].lower()
    elif Image:
        make_og(cfg, icon_src, os.path.join(out_assets, 'og.png')); urls['og'] = '/assets/og.png'
    return urls


def make_og(cfg, icon_img, dst):
    c = cfg['colors']; W, H = 1200, 630
    im = Image.new('RGB', (W, H), c['background']); d = ImageDraw.Draw(im)
    for x in range(0, W, 30):                       # faint pixel grid
        d.line([(x, 0), (x, H)], fill=mix(c['background'], c['dark'], .05))
    for y in range(0, H, 30):
        d.line([(0, y), (W, y)], fill=mix(c['background'], c['dark'], .05))
    logo = (icon_img.resize((240, 240), Image.LANCZOS) if icon_img is not None else logo_png(cfg, 264))
    im.paste(logo, (90, (H - logo.size[1]) // 2), logo)
    name = cfg['site']['name']
    if BA.can_wordmark(name):
        g = BA.wordmark_grid(name); gw = len(g[0]); cell = max(6, min(22, 680 // gw))
        x0, y0 = 400, H // 2 - 4 * cell
        for y, row in enumerate(g):
            for x, k in enumerate(row):
                if k != '.':
                    d.rectangle([x0 + x * cell, y0 + y * cell, x0 + x * cell + cell - 1, y0 + y * cell + cell - 1],
                                fill=c['dark'] if k == 'O' else mix(c['accent'], c['light'], .4))
    d.rectangle([0, H - 18, W, H], fill=c['primary'])
    im.save(dst, optimize=True)
