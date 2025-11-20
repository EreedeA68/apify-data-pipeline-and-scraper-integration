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
# Apify_Handler — Quick Start & Usage

A small, client-friendly runner for running Apify actors with per-file example inputs.

This README gives short, practical instructions so clients can list actors, inspect examples, and run them locally.

**Key points (short)**
- Examples live under `inputs/<actor-folder>/` and use numeric, descriptive filenames like `01-natgeo.json`.
- `run.py` resolves actor IDs or slugs to vendor-preserving folders (e.g., `apify/facebook-posts-scraper` → `apify-facebook-posts-scraper`).
- API runs require an environment variable `APIFY_TOKEN` or `APIFY_API_TOKEN` (no interactive token setup).
- The `scripts/` migration helpers have been archived; runtime no longer depends on them.

---

## Quick setup (Windows PowerShell)

```powershell
cd 'C:\Users\abdulmalik\Desktop\clients repo\Apify_Handler'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Note: tests and CI expect Python 3.10+.

## Common commands (client-friendly)

- List available actor folders:

```powershell
python run.py actors
```

- List example files for an actor (accepts slug or actor id):

```powershell
python run.py examples apify__facebook-posts-scraper
# or using actor id
python run.py examples apify/facebook-posts-scraper
```

- Run a job by job name (uses `jobs.json` mapping):

```powershell
python run.py run --job instagram_hashtag_scrape
```

- Run an actor example directly (shorthand):

```powershell
# shorthand: actor id + example index
python run.py apify/facebook-posts-scraper example 1

# explicit mode using run command
python run.py run --actor_id apify/facebook-posts-scraper --example 1
```

- Dry-run (preview inputs without contacting Apify):

```powershell
python run.py run --actor_id apify/facebook-posts-scraper --example 1 --dry-run
```

## Example filename & folder conventions

- Actor folders: `inputs/<vendor>-<actor-name>/` (vendor underscores converted to hyphens).
  - Example: `apify-facebook-posts-scraper`
- Example files: use a numeric prefix and short descriptive token: `01-short-desc.json`, `02-other.json`, etc.
  - This makes listing stable and human-readable.
- Legacy `example-<n>.json` files are still supported; the runner lists both forms.

## Authentication

- The runner requires an Apify token for live API calls. Set one of these environment variables:

PowerShell example:

```powershell
setx APIFY_TOKEN "your_token_here"
# After setx you need to open a new shell for the var to be available.
```

When running commands that call Apify (e.g. `run` without `--dry-run`) the script will abort if no token is present.

## Interactive mode

- Running `python run.py` with no arguments launches an interactive menu to pick a job and an example.
- Current behavior: interactive mode selects a single job/preset and then the script runs and exits. To run another actor, re-run `python run.py`.
- If you prefer to run multiple jobs in one session, we can add a simple menu loop that re-displays the choices after each run — tell us if you want that UX change.

## Results & logs

- Results are saved under `results/<actor_slug>/<TIMESTAMP>_<id>/result.json` with a `manifest.json` for traceability.
- If `--overwrite` is used the runner archives matching prior runs under `results/backups_auto/<actor_slug>/` (safe-archive behavior).

## Troubleshooting & tips

- If examples are missing, confirm the folder name under `inputs/` and that files follow the `01-*.json` or `example-*.json` patterns.
- Use `--dry-run` to validate inputs and preview the first few lines of the JSON payload without consuming Apify resources.
- To debug encoding issues on Windows, ensure the virtualenv Python is used and files are saved in UTF-8.

## For maintainers (brief)

- Migration helpers previously lived under `scripts/`; they were archived during the reorg. Git history contains the original migration scripts if you need them.
- Recommended CI checks: `python -m pytest -q`, `python run.py actors`, and `python run.py examples <known-actor>` as a smoke test in PRs.

---

If you want, I can:
- Add an interactive loop so users can run multiple jobs without restarting the script.
- Add short client-facing email text summarizing this change.
- Create a short `docs/CHANGELOG.md` entry describing the rename/migration.

What would you like next?
```



Note about commit hooks
