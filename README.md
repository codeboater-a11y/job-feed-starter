# job-feed-starter

A small Python job feed that cleans and searches the fictional listings in `data/jobs.json`.

Run the tests with `python -m pip install pytest` and `python -m pytest -q`.

Start the app from the project directory with `python -m jobfeed.server`, then open `http://127.0.0.1:8000` for the mobile-first fresher feed. The page has a city filter and role search.

The API is available at `GET /jobs` on `http://127.0.0.1:8000`; optional `city` and `q` parameters filter by normalized city and role title, for example `/jobs?city=Pune&q=analyst`. Results default to fresher listings and are sorted newest first.

The root `render.yaml` and `Dockerfile` provide a Render Blueprint deployment configuration. The server uses the platform-provided `PORT` and binds to all interfaces when deployed.
