# Notes
- Broke: experience ranges used the upper bound; city aliases and duplicate keys were case-sensitive.
- Changed: use the lowest experience bound and normalize city/company/title values before matching.
- Added: `search()` filters by city and role, defaults to fresher jobs, and sorts newest first.
- Added: dependency-free `GET /jobs` API with `city` and `q` query parameters.
- Added: responsive mobile-first feed page with live city and role filters.
- Hardened: bounded and validated query inputs, security headers, HTTPS-only job links, redacted query logs, and non-root container.
- Tests: supplied tests unchanged; `python -m pytest -q` passes (3 passed).
- Live demo: https://job-feed-starter-yfkn.onrender.com (Render Free may cold-start after inactivity).
- Kept fictional listings and the original tests unchanged.
