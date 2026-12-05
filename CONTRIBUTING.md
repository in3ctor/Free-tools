# Contributing to in3ctor

Thanks for helping! Bug reports, translations, new tools and fixes are all welcome.

## Ground rules

- **Tools must run in the browser.** No server-side processing, no uploads, no API keys, no paid services. If a tool truly needs the network, mark its engine with `"network": true` so the page says so.
- **No tracking** — no analytics, ads or third-party scripts by default.
- Keep URLs stable: never rename an existing tool slug.
- Python 3.10+ standard library only for the builder (Pillow stays optional).

## Set up

```bash
git clone https://github.com/YOUR-NAME/in3ctor.git && cd in3ctor
python3 in3ctor.py build && python3 in3ctor.py serve
python3 -m unittest discover -s tests -v
```

For the browser smoke test: `pip install playwright Pillow && python3 -m playwright install chromium && python3 tests/smoke.py --filter <slug>`.

## Adding a tool

1. **Engine** — create `engines/<engine>.html`. It starts with a JSON comment holding its English strings:
   ```html
   <!--{"en": {"label": "Your text"}, "libs": [], "howto": "text"}-->
   <div class="panel">…{{label}}…</div>
   <script>(()=>{ const {$}=T; /* use L.label for strings, P for page params */ })();</script>
   ```
   In HTML use `{{key}}` (engine string) or `{{ui.key}}` (shared). In scripts use `L.key`. Shared helpers are in `assets/app.js` (`T.$`, `T.dropzone`, `T.resultList`, `T.download`, …).
2. **Page** — add it to `catalog_pages.py`: `page('my-tool', 'engine', 'category', icon, 'Name', 'One-line description')`.
3. **Icon** — optionally map the engine to a Tabler icon in `icons.py`. If the icon is new, copy its SVG from Tabler Icons into `vendor/tabler-icons/icons/`.
4. **Translations** — run `python3 build.py`; it prints how many strings each language is missing. Add them (see below).
5. Build, open the page, and run `python3 tests/smoke.py --filter my-tool`.

## Translations

Each language has a folder `i18n/<lang>/`:

- `*.tsv` — one `key<TAB>text` per line, e.g. `ui.search_btn	بحث`.
- `*.blk` — blocks for engines: a line `@engine`, then one translation per engine key **in alphabetical key order**. Use `~` to keep the English text.

Missing strings fall back to English, so partial translations are fine.

## Pull requests

- One topic per pull request; describe what changed and how you tested it.
- Run `python3 -m unittest discover -s tests` and, for tool changes, the smoke test for the tools you touched.
- By contributing you agree your work is released under the MIT licence.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
