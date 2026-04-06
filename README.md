# Apify_Handler

A lightweight runner for executing Apify actors with local JSON inputs.

## What this project does

- Runs jobs defined in jobs.json
- Supports per-actor example inputs under inputs/
- Validates payloads with dry-run mode
- Saves run outputs and manifests under results/
- Includes test and tooling workflows for local development

## Project layout

- run.py: CLI runner and interactive mode
- jobs.json: friendly job name to actor mapping
- inputs/: per-actor example input JSON files
- tools/cli.py: helper tooling (populate examples, validate, generation tasks)
- results/: saved run outputs and manifests
- tests/: pytest suite

## Quick start (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Optional test run:

```powershell
python -m pytest -q
```

## Common commands

List actors:

```powershell
python run.py actors
```

List examples for one actor folder:

```powershell
python run.py examples apify-facebook-posts-scraper
```

Run a mapped job using an example index:

```powershell
python run.py run --job instagram_hashtag_scrape --example 4
```

Run with a direct input file:

```powershell
python run.py run --actor_id apify/facebook-posts-scraper --input_json inputs/apify-facebook-posts-scraper/01-natgeo.json
```

Dry-run validation only:

```powershell
python run.py run --job instagram_hashtag_scrape --example 4 --dry-run
```

## Input conventions

- Actor folder format: inputs/vendor-actor-name/
- Example file formats supported:
  - example-N.json
  - NN-short-name.json

## Authentication

Set one of these environment variables before live runs:

- APIFY_TOKEN
- APIFY_API_TOKEN

PowerShell example:

```powershell
setx APIFY_TOKEN "your_token_here"
```

Open a new terminal after setx.

## Output behavior

- Results are written to results/
- Each run creates a result file and a manifest for traceability
- Overwrite mode archives previous matching outputs to backup paths

## Interactive mode

Run without arguments:

```powershell
python run.py
```

It will prompt for a job and an input example, run once, then exit.

## Troubleshooting

- Missing examples: confirm folder and filename pattern under inputs/
- API failures: verify APIFY_TOKEN/APIFY_API_TOKEN is available
- Invalid JSON: run with dry-run first
- Windows encoding issues: use virtualenv Python and UTF-8 files

## Maintainer notes

Recommended smoke checks:

```powershell
python -m pytest -q
python run.py actors
python run.py examples apify-facebook-posts-scraper
```

## Client visualization pack

For client demos and non-technical walkthroughs:

- docs/CLIENT_OVERVIEW.html
- docs/PROJECT_OVERVIEW.md
- docs/VISUALIZATION_GUIDE.md
