# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-12-05

First open-source release, based on the code that powers in3ctor.com.

### Added
- Settings file `config/site.json` (with `defaults.json` fallback and validation) for name, domain, logo, favicon, colours, fonts, languages, tool categories, SEO, contact, social links, footer, projects, About text and server.
- Interactive installer `python3 in3ctor.py setup`, plus `customize`, `build`, `serve`, `update` and `doctor` commands; `install.sh`, `install.ps1` and `install.cmd` launchers.
- Install methods: built-in local server, Docker, Docker Compose, Linux + nginx, Linux systemd service.
- Generated brand kit: theme colours with automatic dark mode, default pixel logo, favicons, share image, pixel wordmark for Latin names, neutral city skyline.
- Default language can be any of the 12 languages (served at the site root); languages and categories can be switched off.
- Unit tests, a browser smoke test for every tool, and GitHub Actions.

### Changed
- Fonts are no longer loaded from Google Fonts by default (system fonts; opt-in via `fonts.google_css2`).
- The Buy Me a Coffee widget is opt-in via `contact.bmc_widget_id`.
- The Markdown → HTML preview now renders inside a sandboxed iframe.
- The ffmpeg core is left out of the build when no audio/video tools are enabled.

### Removed
- The original site's personal branding, About text, contact details and project links.
