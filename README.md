# Apify_Handler

A small, testable runner and tooling collection for running Apify actors and managing canonical input bundles.
# Apify_Handler

A small, testable runner and tooling collection for running Apify actors and managing per-file input examples.

This repository provides:
- a lightweight `run.py` driver to run jobs and stream or save results locally
- `tools/cli.py` — helper tooling (populate examples, validate inputs, list actors/examples)
- fixtures and a deterministic fake Apify client for fast offline tests (`tests/conftest.py`)

This README is written to be client-friendly and gives step-by-step instructions for common tasks.

## Quickstart (local development)

Prerequisites
- Python 3.10+ (recommended)
- Git
- An Apify API token (set as env var `APIFY_TOKEN` when running live actors)

Install

```powershell
cd 'c:\Users\abdulmalik\Desktop\clients repo\Apify_Handler'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run tests

```powershell
python -m pytest -q
```



```powershell
#+ Apify_Handler

A small, testable runner and tooling collection for running Apify actors and managing per-file input examples.

This repository provides:
- a canonical job registry (`jobs.json`) mapping friendly job names to `actor_id` and `params_file`
- a `run.py` driver to run jobs and stream results to disk (supports `--example` to use per-actor example inputs)
- `tools/cli.py` — a single CLI for generating and managing per-actor examples and auxiliary input tooling
- test fixtures and a deterministic fake Apify client for offline tests (`tests/conftest.py`)

This README documents the current per-file inputs workflow (preferred) and the available tooling.

## Quickstart (local development)

Prerequisites
- Python 3.10+ (recommended)
- Git
- An Apify API token (set as env var `APIFY_TOKEN` or `APIFY_API_TOKEN` when running live actors)

Install

```powershell
cd 'c:\Users\abdulmalik\Desktop\clients repo\Apify_Handler'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run tests

```powershell
python -m pytest -q
```

## Per-file inputs (recommended)

We now prefer a per-file inputs workflow where each actor/job has small, editable JSON example files. Put them under:

```
inputs/<actor_slug>/example-<n>.json
```

Why per-file examples?
- Easier to edit and review small examples during iterative testing
- Simpler to run single examples locally.
- Works well with the interactive rerun and backup flows implemented in the runner

Generate per-actor example files

```powershell
python tools/cli.py populate-examples --actor <actor_slug> [--count N]
```

This writes example JSONs to `inputs/<actor_slug>/` and (optionally) an Excel workbook under `docs/actors/<actor_slug>/` for review.

Running examples (client-friendly)

We recommend the short, client-friendly shorthand for running examples locally. Use the runner's shorthand form to pick a per-actor example quickly.

PowerShell examples (recommended for clients):

```powershell
# Run example #4 for a mapped job name (uses `jobs.json` mapping)
python run.py instagram_hashtag_scrape example 4

# Or run directly by actor id and example number:
python run.py apify/facebook-posts-scraper example 1

# If you need to validate/preview without contacting Apify (dry-run):
python run.py run --actor_id apify/facebook-posts-scraper --example 1 --dry-run
```

Notes:

- `--example <n>` picks `inputs/<actor_slug>/example-<n>.json` (if present)
- For live runs set an Apify token first:

```powershell
setx APIFY_TOKEN "<your_token>"
```

- `--overwrite` triggers safe-archive behavior: prior matching run folders are moved into `results/backups_auto/<actor_slug>/` rather than deleted. Use `--force` to permanently remove backups.

Saved results and logs (current behavior)

- Per-run directories: `results/<actor_slug>/<TIMESTAMP>_<id>/` which contain `result.json` and `manifest.json` for traceability
- Automatic safe backups: archived prior runs are kept under `results/backups_auto/<actor_slug>/`
- Interactive logs: `logs/interactive/<actor_slug>/example-<n>_<timestamp>.log`

Encoding and Windows notes

- JSON files are read with `utf-8-sig` to handle BOMs.
- When the runner spawns child Python processes it forces UTF-8 in the environment (`PYTHONIOENCODING='utf-8'`, `PYTHONUTF8='1'`) to avoid encoding issues on Windows.

## Notes on inputs

This project uses per-file inputs as the recommended workflow. Put example files under `inputs/<actor_slug>/example-<n>.json` and run them directly with the runner. Tests include fixtures that recreate any required per-file inputs during test setup.

## Jobs configuration (`jobs.json`)

`jobs.json` maps friendly job names to `actor_id` and a `params_file` (path to a JSON payload in `inputs/`). Example:

```json
{
  "job_scraper_sf": {
    "actor_id": "apify/instagram-scraper",
  "params_file": "inputs/xmiso_scrapers__example-actor/example-1.json"
  }
}
```

When using `--example`, the runner will prefer the per-actor example file over a bundle lookup.

## Tools & useful commands

- `tools/cli.py populate-examples --actor <slug> [--count N]` — create example JSONs for an actor
- `tools/cli.py validate-inputs` — schema checks for inputs
```
- `tools/cli.py validate-inputs` — schema checks for inputs
- Rerun helpers (under `tools/`): identify failing examples (`failing_examples.json`), rerun only failed examples with safe backups, and produce rerun summaries. These are used during live-testing iterations.

Run a mapped job (example):

```powershell
python run.py run --job "instagram_hashtag_scrape" --dir results
```

Run a direct actor run (alternate):

```powershell
python run.py run --actor_id apify/some-actor --input_json inputs/input_01.json --dir results
```

## Tests and fixtures

- The test suite uses pytest. `tests/conftest.py` provides the `mock_apify_client` fixture which uses a `FakeApifyClient` so tests run offline and deterministically.

Run tests:

```powershell
pytest -q
```

## Troubleshooting & best practices

- Keep `APIFY_TOKEN`/`APIFY_API_TOKEN` secret and set it in your environment when performing live runs.
- If a run fails with schema validation errors, open the example file under `inputs/<actor_slug>/` and adjust fields to match the actor input schema (see `docs/ACTORS_CATALOG.md` for canonical schemas and allowed enum values).
- For interactive debugging, run a single example and tee the output to a log file (PowerShell example above).
- If you hit Apify account limits (e.g., "Monthly usage hard limit exceeded"), either reduce run intensity or upgrade your Apify plan.

## Contact & support

If you need help, open an issue or contact the repository maintainer.

---

This README focuses on the current per-file example workflow. The legacy bundle workflow is preserved only for compatibility and CI determinism; prefer per-actor `example-*.json` files for development and interactive testing.
python run.py examples apify-facebook-posts-scraper

- Jobs mapping: `jobs.json`

## Client cheat-sheet

One-line commands clients can use (PowerShell):

List actors (no token needed):

```powershell
python run.py actors
```

List examples for an actor (shows numbered list):

```powershell
python run.py examples apify__facebook-posts-scraper
```

Run example #1 for an actor (shorthand):

python run.py examples apify-facebook-posts-scraper
python run.py apify/facebook-posts-scraper example 1
```

Dry-run (validate & preview without contacting Apify):

```powershell
python run.py run --actor_id apify/facebook-posts-scraper --example 1 --dry-run
```

Note about commit hooks

The optional local `commit-msg` hook and installer script were removed from the repository by request. If you want to reintroduce a local hook, add it to `.githooks/` and set `git config --local core.hooksPath .githooks` on your machine.


