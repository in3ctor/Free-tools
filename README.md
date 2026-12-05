# in3ctor — self-hosted browser tools

**553 free tools in 12 languages that run entirely in the visitor's browser.** Compress images, merge PDFs, make QR codes, convert units, format JSON, trim audio and much more — files never leave the device.

in3ctor is a static site generator: it turns a catalogue of tool "engines" into thousands of fast, SEO-ready pages (one per tool and language). Install it on your own server, give it your name, logo and colours, and you have your own tools site.

[العربية](README.ar.md)

---

## Features

- **553 tools, 13 categories** — QR codes, images, PDF, text, developer, converters, calculators, security, design, audio & video, everyday utilities, social media, languages.
- **Private by design** — tools run in the browser (JavaScript + WebAssembly). No uploads, no accounts, no tracking, no external fonts.
- **12 languages** with right-to-left support: English, العربية, Français, Español, Türkçe, Bahasa Indonesia, Deutsch, Português, Русский, हिन्दी, اردو, فارسی.
- **Your brand** — name, logo, favicon, colours, fonts, default language, footer, links and About text, all from one settings file.
- **SEO built in** — canonical URLs, hreflang, sitemap, robots.txt, Open Graph image, structured data.
- **Light and dark mode**, a collapsible sidebar and a mobile menu.
- **Static output** — host the `dist/` folder anywhere: nginx, Apache, Caddy, a CDN, GitHub Pages.

## Quick start

You need **Python 3.10+**. Pillow is optional (it adds PNG favicons and the share image).

```bash
git clone https://github.com/YOUR-NAME/in3ctor.git
cd in3ctor
./install.sh                 # Linux / macOS
```

On Windows, double-click `install.cmd` (or run `powershell -ExecutionPolicy Bypass -File install.ps1`).

The installer asks for:

| Question | Example | Default |
|---|---|---|
| Site name | `My Tools` | `Toolbox` |
| Domain | `tools.example.com` | `http://localhost:8080` |
| Logo image | `~/logo.png` | built-in pixel logo |
| Favicon | `~/icon.png` | made from the logo |
| Colours | a palette or 5 hex colours | `ocean` |
| Default language | `ar` | `en` |
| Tools | `all` or `pdf,images,qr` | `all` |
| Contact email / support link | optional | hidden |
| Port | `8080` | `8080` |
| How to run | `local`, `docker`, `compose`, `linux-nginx`, `linux-service` | `local` |

It then saves your settings, installs Pillow if you agree, builds the site and starts it.

## Ways to run it

| Method | Best for | What happens |
|---|---|---|
| `local` | trying it out, macOS, Windows | built-in Python web server: `python3 in3ctor.py serve` |
| `compose` | servers (recommended) | `docker compose up -d --build`, nginx inside the container |
| `docker` | servers without Compose | `docker build` + `docker run` |
| `linux-nginx` | Linux servers that already run nginx | copies the site to `/var/www/<name>` and adds an nginx site |
| `linux-service` | small Linux servers without nginx | a systemd service running the built-in server |

### Docker Compose

```bash
cp config/site.example.json config/site.json    # edit it, or run: python3 in3ctor.py setup
docker compose up -d --build
```

The site is on `http://localhost:8080` (change `PORT` in `.env`). Your `config/` folder is mounted into the container; the container rebuilds the site on start only when your settings change.

### Plain Docker

```bash
docker build -t in3ctor-site .
docker run -d --name in3ctor-site -p 8080:80 -v "$PWD/config:/app/config" --restart unless-stopped in3ctor-site
```

### Linux with nginx

```bash
sudo apt install python3 python3-pil nginx git
git clone https://github.com/YOUR-NAME/in3ctor.git && cd in3ctor
python3 in3ctor.py setup          # choose "linux-nginx"
sudo certbot --nginx -d tools.example.com   # HTTPS
```

### Any static host

```bash
python3 in3ctor.py build          # then upload the dist/ folder
```

Serve `.wasm` as `application/wasm`, and make `/path` resolve to `/path/index.html` (`try_files $uri $uri/ =404;` in nginx). See `deploy/nginx-site.conf`.

## Customise without reinstalling

```bash
python3 in3ctor.py customize                     # the same questions, with your current answers as defaults
python3 in3ctor.py customize --set site.name="Acme Tools" colors.primary="#225588"
python3 in3ctor.py customize --set brand.logo=~/new-logo.png
```

The site is rebuilt and, for nginx/systemd/Compose installs, refreshed automatically.

All settings live in **`config/site.json`** (anything missing falls back to `defaults.json`). See [`config/site.example.json`](config/site.example.json) for every option:

| Section | Keys |
|---|---|
| `site` | `name`, `domain`, `tagline`, `description` (+ `description_ar`, …), `year_from` |
| `brand` | `logo`, `favicon`, `og_image`, `hero_image`, `wordmark` (`auto`/`text`), `footer_art` (`city`/`kuwait`/`none`), `logo_icon` |
| `colors` | `background`, `light`, `accent`, `primary`, `dark` — dark mode is derived automatically |
| `fonts` | `body`, `body_rtl`, `mono`, `files` (self-hosted fonts), `google_css2` (opt-in) |
| `languages` | `default`, `enabled` (`"all"` or a list) |
| `tools` | `categories` (`"all"` or a list), `popular` |
| `seo` | `indexable`, `twitter` |
| `contact` | `email`, `support_url`, `support_label`, `bmc_widget_id` |
| `social` | `github`, `x`, `instagram`, `youtube`, `linkedin`, `facebook`, `tiktok`, `telegram`, `whatsapp` |
| `footer` | `text`, `links` |
| `projects` | list of `{name, url, description, icon}` |
| `about` | `intro` (+ `intro_ar`, …), `owner` |
| `server` | `port`, `method` |

Brand files can be anywhere on disk; the installer copies them into `config/brand/`.

## Updating

```bash
python3 in3ctor.py update
```

This backs up `config/` to `backups/`, runs `git pull --ff-only`, rebuilds and refreshes the running site. Your settings, logo and colours are safe because **`config/` is never tracked by git** and is mounted as a volume in Docker.

If you downloaded a ZIP instead of cloning: download the new release, copy your old `config/` folder into it, and run `python3 in3ctor.py build`.

## Commands

| Command | Does |
|---|---|
| `python3 in3ctor.py setup` | interactive installer (`--answers file.json --yes` for unattended installs) |
| `python3 in3ctor.py customize` | change settings and rebuild |
| `python3 in3ctor.py build` | build `dist/` |
| `python3 in3ctor.py serve [--port N]` | serve `dist/` locally |
| `python3 in3ctor.py update` | update and rebuild, keeping your settings |
| `python3 in3ctor.py doctor` | check Python, Pillow, git, Docker, nginx and your settings |

## Project layout

```
build.py            site generator (pages, sitemap, sprites)
catalog.py          categories and shared interface strings
catalog_pages.py    the list of tool pages (slug → engine + parameters)
engines/            one HTML+JS file per tool engine (221 engines)
gen/                generators that write some engines
i18n/<lang>/        translations (.tsv key/value and .blk blocks)
assets/             CSS, shared JS, third-party libraries (assets/lib)
siteconfig.py       settings loading and validation
brandkit.py         theme.css, logo, favicons and share image from your settings
in3ctor.py          the command-line tool
config/             YOUR settings and brand files (git-ignored)
deploy/, docker/    nginx and systemd templates, Docker entrypoint
tests/              unit tests and a browser smoke test for every tool
```

## Development

```bash
python3 -m unittest discover -s tests -v                   # fast checks
pip install playwright Pillow && python3 -m playwright install chromium
python3 in3ctor.py build && python3 tests/smoke.py         # opens every tool page in a browser
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for adding a tool or a translation.

## Privacy and network use

Tools work offline once a page is loaded. A few tools need the network by nature and say so on the page (for example the YouTube thumbnail downloader, which loads images from YouTube). The site loads no analytics, ads or external fonts unless you turn on `fonts.google_css2` or `contact.bmc_widget_id`.

## Licence

The in3ctor code is released under the [MIT licence](LICENSE). Bundled third-party libraries keep their own licences — notably the ffmpeg WebAssembly core used by the audio & video tools is **GPL-2.0-or-later** (leave out the `media` category and it is not shipped). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
