# Notes
- Broke: experience ranges used the upper bound; city aliases and duplicate keys were case-sensitive.
- Changed: use the lowest experience bound and normalize city/company/title values before matching.
- Added: `search()` filters by city and role, defaults to fresher jobs, and sorts newest first.
- Added: dependency-free `GET /jobs` API with `city` and `q` query parameters.
- Added: responsive mobile-first feed page with live city and role filters.
- Discarded the upper-bound range parsing and case-sensitive duplicate matching; kept the source data and tests unchanged.
- Not deployed: Render config is included, but its GitHub authorization control remained disabled.
