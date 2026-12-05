# Your settings live here

- `site.json` — your settings (created by `python3 in3ctor.py setup`). Anything missing falls back to `../defaults.json`.
- `brand/` — your logo, favicon, share image and fonts.

This folder is ignored by git and mounted as a volume in Docker, so **updates never touch it**.
Back it up together with your server. `python3 in3ctor.py update` also saves a copy in `backups/` before updating.

See `site.example.json` for every available setting.
