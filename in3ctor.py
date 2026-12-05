#!/usr/bin/env python3
"""in3ctor command-line tool: install, customise, build, serve and update your tools site.

  python3 in3ctor.py setup        interactive installer (asks questions, builds, starts the site)
  python3 in3ctor.py customize    change name, logo, colours, languages... without reinstalling
  python3 in3ctor.py build        build the static site into dist/
  python3 in3ctor.py serve        serve dist/ locally (default port from your settings)
  python3 in3ctor.py update       pull the latest version and rebuild, keeping your settings
  python3 in3ctor.py doctor       check that everything needed is installed

Only the Python standard library is required. Pillow (optional) adds PNG favicons and the share image.
"""
import argparse, datetime, functools, hashlib, http.server, json, os, re, shutil, socketserver, subprocess, sys, tarfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import siteconfig as SC  # noqa: E402

for _s in (sys.stdout, sys.stderr):   # Windows consoles: never crash on Arabic/Hindi text
    try: _s.reconfigure(errors='replace')
    except Exception: pass

DIST = os.environ.get('IN3CTOR_OUT') or os.path.join(ROOT, 'dist')
MIN_PY = (3, 10)
LANG_NAMES = {'en': 'English', 'ar': 'العربية', 'fr': 'Français', 'es': 'Español', 'tr': 'Türkçe', 'id': 'Bahasa Indonesia',
              'de': 'Deutsch', 'pt': 'Português', 'ru': 'Русский', 'hi': 'हिन्दी', 'ur': 'اردو', 'fa': 'فارسی'}
CAT_NAMES = {'qr': 'QR codes', 'images': 'Images', 'pdf': 'PDF', 'text': 'Text', 'dev': 'Developers', 'convert': 'Converters',
             'calc': 'Calculators', 'security': 'Security', 'design': 'Design', 'media': 'Audio & video', 'utilities': 'Everyday utilities',
             'social': 'Social media', 'language': 'Languages'}
PRESETS = {
    'ocean':     {'background': '#F4F5F1', 'light': '#DCE6F2', 'accent': '#8DB3E2', 'primary': '#2F5D8C', 'dark': '#1B2A3A'},
    'pistachio': {'background': '#F7F3E8', 'light': '#DCE8B9', 'accent': '#A8C66C', 'primary': '#52763C', 'dark': '#20351E'},
    'sand':      {'background': '#FAF6EF', 'light': '#F1DEC4', 'accent': '#E0A96D', 'primary': '#9A5B22', 'dark': '#3A2414'},
    'plum':      {'background': '#F7F4F8', 'light': '#E7D9EE', 'accent': '#B993CF', 'primary': '#6B3F87', 'dark': '#2A1736'},
    'graphite':  {'background': '#F3F3F1', 'light': '#E1E3E6', 'accent': '#A9B1BB', 'primary': '#3F4A57', 'dark': '#161A1F'},
}
METHOD_HELP = {
    'local': 'Run here with the built-in Python server (good for testing, macOS, Windows)',
    'docker': 'One Docker container (nginx inside)',
    'compose': 'Docker Compose (recommended for servers)',
    'linux-nginx': 'Linux server: copy the site to /var/www and add an nginx site (needs sudo)',
    'linux-service': 'Linux server: run the built-in server as a systemd service (needs sudo)',
}

# ------------------------------------------------------------------ terminal helpers
COLOR = sys.stdout.isatty() and (os.name != 'nt' or 'WT_SESSION' in os.environ or 'TERM' in os.environ)
def c(code, s): return f'\033[{code}m{s}\033[0m' if COLOR else s
def info(s): print(c('36', '› ') + s)
def ok(s): print(c('32', '✓ ') + s)
def warn(s): print(c('33', '! ') + s)
def fail(s): print(c('31', '✗ ') + s, file=sys.stderr)
def title(s): print('\n' + c('1', s))


class Asker:
    """Asks questions on the terminal, or takes answers from a JSON file (--answers) for unattended installs."""
    def __init__(self, answers=None, assume_defaults=False):
        self.answers = answers or {}; self.defaults = assume_defaults

    def ask(self, key, prompt, default='', check=None, norm=None):
        while True:
            if key in self.answers:
                v = str(self.answers[key])
            elif self.defaults or not sys.stdin.isatty():
                v = str(default)
            else:
                hint = f' [{default}]' if default not in ('', None) else ''
                try:
                    v = input(f'{prompt}{c("2", hint)}: ').strip()
                except EOFError:
                    v = ''
                v = v or str(default)
            if norm: v = norm(v)
            err = check(v) if check else ''
            if not err:
                return v
            fail(err)
            if key in self.answers or self.defaults or not sys.stdin.isatty():
                sys.exit(2)

    def choose(self, key, prompt, options, default):
        """options: list of (value, label). Accepts number or value."""
        print(prompt)
        for i, (v, label) in enumerate(options, 1):
            print(f'  {i:>2}) {label}' + (c('2', '  (default)') if v == default else ''))
        vals = [v for v, _ in options]
        def norm(x):
            x = x.strip()
            return vals[int(x) - 1] if x.isdigit() and 1 <= int(x) <= len(vals) else x
        return self.ask(key, '  Choose', default, check=lambda x: '' if x in vals else f'Pick 1-{len(vals)} or one of: {", ".join(vals)}', norm=norm)

    def yes(self, key, prompt, default=True):
        d = 'y' if default else 'n'
        v = self.ask(key, f'{prompt} (y/n)', d, check=lambda x: '' if x.lower() in ('y', 'yes', 'n', 'no', 'true', 'false') else 'Answer y or n.')
        return v.lower() in ('y', 'yes', 'true')


def run(cmd, check=True, **kw):
    info(' '.join(cmd))
    return subprocess.run(cmd, check=check, **kw)


def have(cmd): return shutil.which(cmd) is not None


def pillow_ok():
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


# ------------------------------------------------------------------ brand files
def import_brand_file(path, name):
    """Copy a logo/favicon into config/brand/ so later updates and rebuilds don't depend on the original path."""
    if not path:
        return ''
    src = SC.resolve_path(path)
    os.makedirs(SC.BRAND_DIR, exist_ok=True)
    dst = os.path.join(SC.BRAND_DIR, name + os.path.splitext(src)[1].lower())
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)
    return 'brand/' + os.path.basename(dst)


# ------------------------------------------------------------------ questions
def questions(a, cur, full=True):
    """Returns a new user-config dict built from answers. cur = current merged config (for defaults)."""
    u = SC.load_user()
    def put(path, v):
        d = u
        for k in path[:-1]: d = d.setdefault(k, {})
        d[path[-1]] = v

    title('1. Site identity')
    put(('site', 'name'), a.ask('name', 'Site name', cur['site']['name'], SC.valid_name))
    put(('site', 'domain'), a.ask('domain', 'Domain (example.com, or http://localhost:8080 for testing)', cur['site']['domain'], SC.valid_domain, SC.norm_domain))
    put(('site', 'tagline'), a.ask('tagline', 'Short tagline', cur['site'].get('tagline', '')))

    title('2. Logo and icon  (PNG, JPG, WEBP or SVG — leave empty for the built-in pixel logo)')
    logo = a.ask('logo', 'Path to your logo image', cur['brand'].get('logo', ''), SC.valid_image)
    put(('brand', 'logo'), import_brand_file(logo, 'logo') if logo else '')
    fav = a.ask('favicon', 'Path to the browser icon (favicon); empty = use the logo', cur['brand'].get('favicon', ''), SC.valid_image)
    put(('brand', 'favicon'), import_brand_file(fav, 'favicon') if fav else '')

    title('3. Colours')
    cur_c = cur['colors']
    match = next((k for k, v in PRESETS.items() if {x.upper() for x in v.values()} == {x.upper() for x in cur_c.values()}), 'custom')
    preset = a.choose('palette', 'Colour palette:', [(k, f'{k:<10} {v["primary"]} / {v["accent"]}') for k, v in PRESETS.items()] + [('custom', 'custom — enter your own hex colours')], match)
    if preset == 'custom':
        base = cur_c
        cols = {}
        for key, label in (('primary', 'Main colour (buttons, links)'), ('accent', 'Secondary colour (highlights)'),
                           ('light', 'Light tint (soft backgrounds)'), ('background', 'Page background'), ('dark', 'Text and outlines (dark)')):
            cols[key] = a.ask(f'color_{key}', f'  {label}', base[key], SC.valid_hex, lambda x: x if x.startswith('#') else '#' + x).upper()
    else:
        cols = dict(PRESETS[preset])
    put(('colors',), cols)

    title('4. Language')
    deflang = a.choose('language', 'Default language (shown at the root of the site):', [(k, f'{k}  {v}') for k, v in LANG_NAMES.items()], cur['languages']['default'])
    put(('languages', 'default'), deflang)
    if full:
        langs = a.ask('languages', 'Languages to include: "all" or codes separated by commas', 'all' if cur['languages']['enabled'] == 'all' else ','.join(cur['languages']['enabled']),
                      check=lambda x: '' if x == 'all' or all(p.strip() in LANG_NAMES for p in x.split(',')) else 'Use "all" or codes like en,ar,fr')
        if langs != 'all':
            lst = [p.strip() for p in langs.split(',') if p.strip()]
            if deflang not in lst: lst.insert(0, deflang)
            put(('languages', 'enabled'), lst)
        else:
            put(('languages', 'enabled'), 'all')

    title('5. Tools')
    cats_cur = cur['tools']['categories']
    print('Categories: ' + ', '.join(f'{k} ({v})' for k, v in CAT_NAMES.items()))
    cats = a.ask('categories', 'Enable "all" or list categories separated by commas', 'all' if cats_cur == 'all' else ','.join(cats_cur),
                 check=lambda x: '' if x == 'all' or (x and all(p.strip() in CAT_NAMES for p in x.split(','))) else f'Use "all" or names from: {", ".join(CAT_NAMES)}')
    put(('tools', 'categories'), 'all' if cats == 'all' else [p.strip() for p in cats.split(',') if p.strip()])

    if full:
        title('6. Contact (optional — leave empty to hide)')
        put(('contact', 'email'), a.ask('email', 'Contact email', cur['contact'].get('email', ''), SC.valid_email))
        put(('contact', 'support_url'), a.ask('support_url', 'Donation / support link', cur['contact'].get('support_url', ''), SC.valid_url))

    title('7. Running the site')
    put(('server', 'port'), int(a.ask('port', 'Port', cur['server']['port'], SC.valid_port)))
    put(('server', 'method'), a.choose('method', 'How should the site run?', [(k, f'{k:<14} {v}') for k, v in METHOD_HELP.items()], cur['server'].get('method', 'local')))
    return u


# ------------------------------------------------------------------ build / serve
def build(quiet=False):
    t0 = datetime.datetime.now()
    if not pillow_ok():
        warn('Pillow is not installed: building with SVG icons only (no PNG favicons or share image). Install it with: python3 -m pip install Pillow')
    env = dict(os.environ)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        fail('Build failed:\n' + (r.stderr or r.stdout)[-3000:])
        sys.exit(1)
    if not quiet:
        print(r.stdout.strip())
    ok(f'Built {DIST} in {(datetime.datetime.now() - t0).seconds}s')
    stamp()


def config_hash():
    h = hashlib.sha256()
    for p in (SC.USER_FILE, SC.DEFAULT_FILE):
        if os.path.exists(p): h.update(open(p, 'rb').read())
    if os.path.isdir(SC.BRAND_DIR):
        for fn in sorted(os.listdir(SC.BRAND_DIR)):
            fp = os.path.join(SC.BRAND_DIR, fn)
            if os.path.isfile(fp): h.update(fn.encode()); h.update(open(fp, 'rb').read())
    h.update(read_version().encode())
    return h.hexdigest()


def stamp():
    open(os.path.join(DIST, '.build-stamp'), 'w').write(config_hash())


def read_version():
    p = os.path.join(ROOT, 'VERSION')
    return open(p).read().strip() if os.path.exists(p) else 'dev'


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{
        '.wasm': 'application/wasm', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.js': 'text/javascript',
        '.webp': 'image/webp', '.woff2': 'font/woff2', '.mjs': 'text/javascript'})

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.exists(path) and not os.path.exists(path + '.html'):
            nf = os.path.join(self.directory, '404.html')
            if os.path.exists(nf):
                body = open(nf, 'rb').read()
                self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(body))); self.end_headers()
                if self.command != 'HEAD': self.wfile.write(body)
                return None
        return super().send_head()

    def log_message(self, fmt, *args):
        if os.environ.get('IN3CTOR_QUIET'): return
        super().log_message(fmt, *args)


def serve(port, host='0.0.0.0'):
    if not os.path.exists(os.path.join(DIST, 'index.html')):
        build()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    handler = functools.partial(Handler, directory=DIST)
    with socketserver.ThreadingTCPServer((host, int(port)), handler) as httpd:
        ok(f'Serving on http://localhost:{port}  (Ctrl+C to stop)')
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print()


# ------------------------------------------------------------------ deploy methods
def env_file(cfg):
    open(os.path.join(ROOT, '.env'), 'w').write(f'PORT={cfg["server"]["port"]}\n')


def deploy(cfg, a, start=True):
    m = cfg['server']['method']; port = cfg['server']['port']
    if m == 'local':
        if start and a.yes('start_now', f'Start the site now on port {port}?', True):
            serve(port)
        else:
            info(f'Start it any time with: python3 in3ctor.py serve')
    elif m in ('docker', 'compose'):
        env_file(cfg)
        if not have('docker'):
            fail('Docker is not installed. Install Docker Desktop (macOS/Windows) or Docker Engine (Linux), then run this again.'); sys.exit(1)
        if m == 'compose':
            run(['docker', 'compose', 'up', '-d', '--build'], cwd=ROOT)
        else:
            run(['docker', 'build', '-t', 'in3ctor-site', '.'], cwd=ROOT)
            subprocess.run(['docker', 'rm', '-f', 'in3ctor-site'], capture_output=True)
            run(['docker', 'run', '-d', '--name', 'in3ctor-site', '--restart', 'unless-stopped', '-p', f'{port}:80',
                 '-v', f'{SC.CONFIG_DIR}:/app/config', 'in3ctor-site'])
        ok(f'Running at http://localhost:{port}  (the container builds the site on first start, give it a minute)')
    elif m == 'linux-nginx':
        linux_nginx(cfg, a)
    elif m == 'linux-service':
        linux_service(cfg, a)


def sudo(cmd):
    return run((['sudo'] if os.geteuid() != 0 else []) + cmd)


def site_slug(cfg):
    return re.sub(r'[^a-z0-9]+', '-', cfg['site']['name'].lower()).strip('-') or 'tools'


def linux_nginx(cfg, a, ask=True):
    if sys.platform != 'linux': fail('linux-nginx works on Linux only.'); sys.exit(1)
    if not have('nginx'):
        fail('nginx is not installed. On Debian/Ubuntu: sudo apt install nginx'); sys.exit(1)
    slug = site_slug(cfg); web = f'/var/www/{slug}'
    host = re.sub(r'^https?://', '', cfg['site']['domain']).split(':')[0]
    conf = open(os.path.join(ROOT, 'deploy', 'nginx-site.conf')).read().replace('__ROOT__', web).replace('__HOST__', host).replace('__PORT__', '80')
    if not ipv6_ok():
        conf = '\n'.join(l for l in conf.split('\n') if 'listen [::]' not in l)
    tmp = os.path.join(ROOT, f'.nginx-{slug}.conf'); open(tmp, 'w').write(conf)
    if ask and not a.yes('confirm_system', f'Copy the site to {web} and write /etc/nginx/sites-available/{slug}.conf?', True):
        info(f'Nothing changed. The nginx config was saved to {tmp}'); return
    sync_dist(web)
    if os.path.isdir('/etc/nginx/sites-available'):        # Debian / Ubuntu layout
        sudo(['cp', tmp, f'/etc/nginx/sites-available/{slug}.conf'])
        sudo(['ln', '-sf', f'/etc/nginx/sites-available/{slug}.conf', f'/etc/nginx/sites-enabled/{slug}.conf'])
    else:                                                  # RHEL / Fedora / Alpine layout
        sudo(['cp', tmp, f'/etc/nginx/conf.d/{slug}.conf'])
    sudo(['nginx', '-t']); reload_nginx()
    state(nginx_root=web)
    ok(f'Live at http://{host}/  — for HTTPS run: sudo certbot --nginx -d {host}')


def ipv6_ok():
    import socket
    try:
        with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as sk:
            sk.bind(('::1', 0))
        return True
    except OSError:
        return False


def reload_nginx():
    pre = ['sudo'] if os.geteuid() != 0 else []
    if have('systemctl') and subprocess.run(pre + ['systemctl', 'reload', 'nginx'], capture_output=True).returncode == 0:
        return ok('nginx reloaded')
    if subprocess.run(pre + ['nginx', '-s', 'reload'], capture_output=True).returncode == 0:
        return ok('nginx reloaded')
    sudo(['nginx']); ok('nginx started')


def sync_dist(web):
    """Swap the new build in atomically-ish: copy to web.new then rename."""
    new = web + '.new'
    sudo(['rm', '-rf', new]); sudo(['cp', '-r', DIST, new])
    sudo(['sh', '-c', f'if [ -d "{web}" ]; then rm -rf "{web}.old" && mv "{web}" "{web}.old"; fi; mv "{new}" "{web}"'])
    if have('id') and subprocess.run(['id', 'www-data'], capture_output=True).returncode == 0:
        sudo(['chown', '-R', 'www-data:www-data', web])


def linux_service(cfg, a):
    if sys.platform != 'linux' or not have('systemctl'): fail('linux-service needs Linux with systemd.'); sys.exit(1)
    slug = site_slug(cfg); port = cfg['server']['port']
    unit = open(os.path.join(ROOT, 'deploy', 'in3ctor.service')).read().replace('__ROOT__', ROOT).replace('__PY__', sys.executable).replace('__PORT__', str(port))
    tmp = os.path.join(ROOT, f'.{slug}.service'); open(tmp, 'w').write(unit)
    if not a.yes('confirm_system', f'Install systemd service "{slug}" on port {port}?', True):
        info(f'Nothing changed. The unit file was saved to {tmp}'); return
    sudo(['cp', tmp, f'/etc/systemd/system/{slug}.service'])
    sudo(['systemctl', 'daemon-reload']); sudo(['systemctl', 'enable', '--now', f'{slug}.service'])
    state(service=slug)
    ok(f'Service "{slug}" running on port {port}. Put nginx or Caddy in front of it for HTTPS.')


STATE = os.path.join(SC.CONFIG_DIR, '.state.json')
def state(**kw):
    s = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if not kw: return s
    s.update(kw); os.makedirs(SC.CONFIG_DIR, exist_ok=True); json.dump(s, open(STATE, 'w'), indent=2); return s


def redeploy(cfg):
    """After a rebuild, refresh whatever is running so changes go live."""
    m = cfg['server']['method']; st = state()
    if m == 'linux-nginx' and st.get('nginx_root'):
        sync_dist(st['nginx_root']); ok('Copied the new build to ' + st['nginx_root'])
    elif m == 'linux-service' and st.get('service'):
        sudo(['systemctl', 'restart', st['service']])
    elif m == 'compose' and have('docker'):
        run(['docker', 'compose', 'up', '-d', '--build'], cwd=ROOT, check=False)
    elif m == 'docker' and have('docker'):
        info('Docker: restart the container to rebuild with your new settings: docker restart in3ctor-site')
    else:
        info('Restart "python3 in3ctor.py serve" if it is running.')


# ------------------------------------------------------------------ commands
def backup_config():
    if not os.path.isdir(SC.CONFIG_DIR): return ''
    os.makedirs(os.path.join(ROOT, 'backups'), exist_ok=True)
    dst = os.path.join(ROOT, 'backups', 'config-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '.tar.gz')
    with tarfile.open(dst, 'w:gz') as tf:
        for name in ('site.json', 'brand', '.state.json'):
            p = os.path.join(SC.CONFIG_DIR, name)
            if os.path.exists(p): tf.add(p, arcname=name)
    return dst


def cmd_setup(args):
    print(c('1', f'\nin3ctor installer  (version {read_version()})'))
    print('Answer the questions; press Enter to keep the value in [brackets].')
    doctor(quiet=True)
    a = Asker(load_answers(args.answers), args.yes)
    cur = SC.load(validate_it=False)
    if os.path.exists(SC.USER_FILE) and not args.answers and not args.yes:
        warn(f'Settings already exist in {SC.USER_FILE}; your current values are shown as defaults.')
    u = questions(a, cur, full=True)
    SC.save_user(u)
    try:
        cfg = SC.load()
    except SC.ConfigError as ex:
        fail(str(ex)); sys.exit(2)
    ok(f'Saved settings to {SC.USER_FILE}')
    install_requirements(a)
    if cfg['server']['method'] not in ('docker', 'compose'):
        build()
    deploy(cfg, a, start=not args.no_start)


def cmd_customize(args):
    a = Asker(load_answers(args.answers), args.yes)
    if args.set:
        u = SC.load_user()
        for kv in args.set:
            if '=' not in kv: fail(f'--set needs key=value, got {kv}'); sys.exit(2)
            k, v = kv.split('=', 1)
            try: v = json.loads(v)
            except ValueError: pass
            if k in ('brand.logo', 'brand.favicon', 'brand.og_image', 'brand.hero_image') and v:
                err = SC.valid_image(v)
                if err: fail(err); sys.exit(2)
                v = import_brand_file(v, k.split('.')[1])
            d = u
            for part in k.split('.')[:-1]: d = d.setdefault(part, {})
            d[k.split('.')[-1]] = v
    else:
        u = questions(a, SC.load(validate_it=False), full=True)
    old = SC.load_user()
    SC.save_user(u)
    try:
        cfg = SC.load()
    except SC.ConfigError as ex:
        SC.save_user(old); fail(str(ex) + '\nYour previous settings were kept.'); sys.exit(2)
    ok('Settings saved.')
    if not args.no_build:
        if cfg['server']['method'] in ('docker', 'compose'):
            redeploy(cfg)
        else:
            build(); redeploy(cfg)


def cmd_update(args):
    bk = backup_config()
    if bk: ok(f'Backed up your settings to {bk}')
    if os.path.isdir(os.path.join(ROOT, '.git')) and have('git'):
        dirty = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if dirty and not args.force:
            fail('You changed files that belong to the project (not just config/):\n' + dirty +
                 '\nMove your changes into config/ (or commit them), or run "update --force" to stash them first.'); sys.exit(1)
        if dirty: run(['git', 'stash', 'push', '-m', 'in3ctor-update'], cwd=ROOT)
        before = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        r = run(['git', 'pull', '--ff-only'], cwd=ROOT, check=False)
        if r.returncode != 0:
            fail('git pull failed; nothing was changed. Check your network or local commits.'); sys.exit(1)
        after = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        ok('Already up to date.' if before == after else f'Updated {before[:7]} → {after[:7]}')
    else:
        warn('This folder is not a git clone. Download the new release, copy your config/ folder into it, then run "python3 in3ctor.py build".')
        if not args.rebuild_only: return
    try:
        cfg = SC.load()
    except SC.ConfigError as ex:
        fail(str(ex)); sys.exit(2)
    if cfg['server']['method'] in ('docker', 'compose'):
        redeploy(cfg)
    else:
        build(); redeploy(cfg)


def install_requirements(a):
    if pillow_ok(): return
    if not a.yes('install_pillow', 'Install Pillow (adds PNG favicons and the share image)?', True): return
    for extra in ([], ['--user'], ['--user', '--break-system-packages']):
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'Pillow'] + extra, capture_output=True, text=True)
        if r.returncode == 0:
            ok('Installed Pillow'); return
    warn('Could not install Pillow automatically; the site will use SVG icons. (Debian/Ubuntu: sudo apt install python3-pil)')


def load_answers(p):
    if not p: return None
    try: return json.load(open(p, encoding='utf-8'))
    except Exception as ex: fail(f'Cannot read answers file {p}: {ex}'); sys.exit(2)


def doctor(quiet=False):
    good = True
    py = sys.version_info[:2]
    if py < MIN_PY: fail(f'Python {".".join(map(str, MIN_PY))}+ is required (you have {py[0]}.{py[1]}).'); sys.exit(1)
    if not quiet: ok(f'Python {sys.version.split()[0]}')
    for name, test, note in (('Pillow', pillow_ok(), 'optional: PNG favicons + share image'),
                             ('git', have('git'), 'needed for "update"'),
                             ('docker', have('docker'), 'needed for docker/compose methods'),
                             ('nginx', have('nginx'), 'needed for linux-nginx method')):
        if not quiet: (ok if test else warn)(f'{name}: {"found" if test else "not found"} ({note})')
    try:
        SC.load()
        if not quiet: ok('Settings are valid' + ('' if os.path.exists(SC.USER_FILE) else ' (defaults — run setup to personalise)'))
    except SC.ConfigError as ex:
        good = False; fail(str(ex))
    return good


def main():
    ap = argparse.ArgumentParser(prog='in3ctor', description='Install, customise and run your in3ctor tools site.')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('setup', 'customize'):
        s = sub.add_parser(name)
        s.add_argument('--answers', help='JSON file with answers (unattended)')
        s.add_argument('--yes', action='store_true', help='accept defaults for anything not answered')
        if name == 'setup': s.add_argument('--no-start', action='store_true', help='do not start the server at the end')
        else:
            s.add_argument('--set', nargs='+', metavar='KEY=VALUE', help='change single settings, e.g. site.name="My Tools" colors.primary=#225588')
            s.add_argument('--no-build', action='store_true')
    sub.add_parser('build')
    s = sub.add_parser('serve'); s.add_argument('--port', type=int); s.add_argument('--host', default='0.0.0.0')
    s = sub.add_parser('update'); s.add_argument('--force', action='store_true'); s.add_argument('--rebuild-only', action='store_true')
    sub.add_parser('doctor')
    s = sub.add_parser('container-start', help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.cmd == 'setup': cmd_setup(args)
    elif args.cmd == 'customize': cmd_customize(args)
    elif args.cmd == 'build': build()
    elif args.cmd == 'serve':
        try: port = args.port or SC.load()['server']['port']
        except SC.ConfigError as ex: fail(str(ex)); sys.exit(2)
        serve(port, args.host)
    elif args.cmd == 'update': cmd_update(args)
    elif args.cmd == 'doctor': sys.exit(0 if doctor() else 1)
    elif args.cmd == 'container-start':   # used by the Docker image: rebuild only when settings or version changed
        sp = os.path.join(DIST, '.build-stamp')
        if os.path.exists(sp) and open(sp).read().strip() == config_hash():
            ok('Settings unchanged; using the existing build.')
        else:
            build(quiet=True)
    else:
        ap.print_help()


if __name__ == '__main__':
    main()
