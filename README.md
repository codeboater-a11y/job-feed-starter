# job-feed-starter

A small Python job feed that cleans and searches the fictional listings in `data/jobs.json`.

Run the tests with `python -m pip install pytest` and `python -m pytest -q`.

Start the app from the project directory with `python -m jobfeed.server`, then open `http://127.0.0.1:8000` for the mobile-first fresher feed. The page has a city filter and role search.

Hosted demo: [Firststep job feed](https://job-feed-starter-yfkn.onrender.com). Render's free instance may spin down when idle, so the first request can take around 50 seconds or more.

The API is available at `GET /jobs` on `http://127.0.0.1:8000`; optional `city` and `q` parameters filter by normalized city and role title, for example `/jobs?city=Pune&q=analyst`. Results default to fresher listings and are sorted newest first.

The API accepts one `city` and one `q` parameter, each at most 100 characters; unknown, duplicate, malformed, and oversized query strings are rejected. Responses include restrictive browser security headers, and the UI only links to HTTPS job URLs.

The root `render.yaml` and `Dockerfile` provide a Render Blueprint deployment configuration. The container runs as a non-root user, excludes tests and environment files from the build context, and the server uses the platform-provided `PORT` while binding to all interfaces when deployed.
