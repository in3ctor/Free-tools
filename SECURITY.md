# Security policy

## Supported versions

Security fixes go into the latest release on the `main` branch. Please update with `python3 in3ctor.py update`.

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's private reporting instead: *Security → Report a vulnerability* on this repository. Include the affected page or file, steps to reproduce and the impact you expect.

You should get a reply within 7 days. We will tell you when a fix is released and credit you if you wish.

## Design notes for reviewers

- in3ctor generates a **static site**: there is no server-side code, database, login or upload endpoint in production.
- Tools process data in the visitor's browser. User-supplied HTML is only rendered inside sandboxed iframes: the HTML preview uses `sandbox="allow-scripts"` without `allow-same-origin`; the Markdown preview uses `sandbox=""` plus a restrictive CSP.
- The builder reads only `config/` and the repository files. Settings are validated (`siteconfig.py`) and every value placed in HTML is escaped.
- The bundled nginx and Python servers send `X-Content-Type-Options`, `Referrer-Policy` and `X-Frame-Options` headers.
- Third-party libraries are vendored in `assets/lib/` (no CDN at runtime). See `THIRD_PARTY_NOTICES.md`.
