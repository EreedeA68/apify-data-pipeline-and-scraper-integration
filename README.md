# Apify_Handler

A small, testable runner and tooling collection for running Apify actors and managing canonical input bundles.

This repository provides:
- a single CLI (`tools/cli.py`) for merging/validating/generating inputs and results
- a `run.py` driver to run jobs listed in `jobs.json` and stream results to disk
- fixtures and a deterministic fake Apify client for fast offline tests (`tests/conftest.py`)
 - a single CLI (`tools/cli.py`) for merging/validating/generating inputs and results (now includes `populate-examples`)
 - a `run.py` driver to run jobs listed in `jobs.json` and stream results to disk (now supports `--example` to prefer per-actor example inputs)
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
python tools/cli.py merge-inputs --source-dir tests/inputs
```

Generate per-key input files from the bundle (tests also do this automatically):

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
tests/inputs/<actor_slug>/example-<n>.json
```

Why per-file examples?
- Easier to edit and review small examples during iterative testing
- Simpler to run single examples locally (no bundle lookup)
- Works well with the interactive rerun and backup flows implemented in the runner

Generate per-actor example files

```powershell
python tools/cli.py populate-examples --actor <actor_slug> [--count N]
```

This writes example JSONs to `tests/inputs/<actor_slug>/` and (optionally) an Excel workbook under `docs/actors/<actor_slug>/` for review.

Running a specific example

The runner prefers per-file inputs when you pass `--example`:

```powershell
setx APIFY_TOKEN "<your_token>"
python run.py run --job <job_name> --example 4 --overwrite --dir results 2>&1 | Tee-Object -FilePath .\logs\interactive\<actor_slug>_example-4.log
```

- `--example <n>` picks `tests/inputs/<actor_slug>/example-<n>.json` (if present).
- `--overwrite` controls safe overwrite/backup semantics for saved result files (see runner docs).

Saved results and logs

- Live run streams: `results/<actor>_results_<runId>.json` (streamed output)
- Per-example saved run: `results/<actor_slug>/<actor_slug>_example-<n>_<timestamp>.json` (timestamped audit copy)
- Manifests: `manifest_*.json` are created alongside saved results for traceability.
- Interactive logs: `logs/interactive/<actor_slug>/example-<n>_<timestamp>.log`

Encoding and Windows notes

- JSON files are read with `utf-8-sig` to handle BOMs.
- When the runner spawns child Python processes it forces UTF-8 in the environment (`PYTHONIOENCODING='utf-8'`, `PYTHONUTF8='1'`) to avoid encoding issues on Windows.

## Compatibility: canonical inputs bundle (legacy / optional)

Historically this project used a single `inputs_bundle.json` (aka "bundle") as the canonical source and tools to split/merge it. That flow still exists for compatibility, but it is no longer the recommended day-to-day workflow.

If you still want to regenerate per-key files from a bundle you can run:

```powershell
python tools/cli.py merge-inputs --source-dir tests/inputs
python tools/cli.py generate-inputs --out-dir tests/inputs
```

Notes:
- The test fixtures (`tests/conftest.py`) will recreate per-file JSONs from `tests/inputs/inputs_bundle.json` if that bundle is present — this preserves deterministic tests for CI.
- Prefer creating per-actor example files via `populate-examples` and editing them directly.

## Jobs configuration (`jobs.json`)

`jobs.json` maps friendly job names to `actor_id` and a `params_file` (path to a JSON payload in `tests/inputs/`). Example:

```json
{
  "job_scraper_sf": {
    "actor_id": "apify/instagram-scraper",
    "params_file": "tests/inputs/xmiso_scrapers__example-actor/example-1.json"
  }
}
```

When using `--example`, the runner will prefer the per-actor example file over a bundle lookup.

## Tools & useful commands

- `tools/cli.py populate-examples --actor <slug> [--count N]` — create example JSONs for an actor
- `tools/cli.py merge-inputs` / `generate-inputs` — legacy bundle helpers (use sparingly)
- `tools/cli.py validate-inputs` — schema checks for inputs
- Rerun helpers (under `tools/`): identify failing examples (`failing_examples.json`), rerun only failed examples with safe backups, and produce rerun summaries. These are used during live-testing iterations.

Run a mapped job (example):

```powershell
python run.py run --job "<job_name>" --dir results
```

Run a direct actor run (alternate):

```powershell
python run.py run --actor_id apify/some-actor --input_json tests/inputs/input_01.json --dir results
```

## Tests and fixtures

- The test suite uses pytest. `tests/conftest.py` provides the `mock_apify_client` fixture which uses a `FakeApifyClient` so tests run offline and deterministically.

Run tests:

```powershell
pytest -q
```

## Troubleshooting & best practices

- Keep `APIFY_TOKEN`/`APIFY_API_TOKEN` secret and set it in your environment when performing live runs.
- If a run fails with schema validation errors, open the example file under `tests/inputs/<actor_slug>/` and adjust fields to match the actor input schema (see `docs/ACTORS_CATALOG.md` for canonical schemas and allowed enum values).
- For interactive debugging, run a single example and tee the output to a log file (PowerShell example above).
- If you hit Apify account limits (e.g., "Monthly usage hard limit exceeded"), either reduce run intensity or upgrade your Apify plan.

## Contact & support

If you need help, open an issue or contact the repository maintainer.

---

This README focuses on the current per-file example workflow. The legacy bundle workflow is preserved only for compatibility and CI determinism; prefer per-actor `example-*.json` files for development and interactive testing.
- CLI: `run.py`

- Jobs mapping: `jobs.json`

