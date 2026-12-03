# apify-data-pipeline-and-scraper-integration

A lightweight runner for executing Apify actors with local JSON inputs, plus an
Agensi skill pack for local leads, hiring intel and social discovery.

## What this project does

- Runs jobs defined in `jobs.json`
- Supports per-actor example inputs under `inputs/`
- Validates payloads with dry-run mode
- Saves run outputs and manifests under `results/`
- Includes test and tooling workflows for local development
- Ships an Agensi skill pack under `agensi-skill/`

## Project layout

- `run.py`: CLI runner and interactive mode
- `jobs.json`: friendly job name to actor mapping
- `inputs/`: per-actor example input JSON files
- `tools/cli.py`: helper tooling (populate examples, validate, generation tasks)
- `results/`: saved run outputs and manifests
- `tests/`: pytest suite
- `agensi-skill/`: Agensi skill pack, build script and tests

## Setup

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Authentication

Set one of these environment variables before live runs:

- `APIFY_TOKEN`
- `APIFY_API_TOKEN`

Linux/macOS:

```bash
export APIFY_TOKEN="your_token_here"
```

Windows PowerShell:

```powershell
$env:APIFY_TOKEN = "your_token_here"
```

For a persistent Windows setting, use `setx APIFY_TOKEN "your_token_here"` and
open a new terminal.

## Commands

| Task | Linux/macOS | Windows PowerShell |
| --- | --- | --- |
| Run tests | `python3 -m pytest -q` | `python -m pytest -q` |
| List actors | `python3 run.py actors` | `python run.py actors` |
| List examples | `python3 run.py examples apify-facebook-posts-scraper` | `python run.py examples apify-facebook-posts-scraper` |
| Run a mapped job | `python3 run.py run --job instagram_hashtag_scrape --example 4` | `python run.py run --job instagram_hashtag_scrape --example 4` |
| Run a direct input | `python3 run.py run --actor_id apify/facebook-posts-scraper --input_json inputs/apify-facebook-posts-scraper/01-natgeo.json` | `python run.py run --actor_id apify/facebook-posts-scraper --input_json inputs/apify-facebook-posts-scraper/01-natgeo.json` |
| Dry-run validation | `python3 run.py run --job instagram_hashtag_scrape --example 4 --dry-run` | `python run.py run --job instagram_hashtag_scrape --example 4 --dry-run` |
| Interactive mode | `python3 run.py` | `python run.py` |

## Agensi skill pack

The pack contains three skills:

- `local-lead-finder`: finds local businesses, including businesses without
  websites, and writes a deduplicated lead list.
- `hiring-intel`: searches LinkedIn and Indeed, merges the results, and removes
  duplicate postings.
- `social-discovery`: ranks TikTok and Instagram posts by engagement.

Build the pack:

Linux/macOS:

```bash
python3 agensi-skill/build.py
```

Windows PowerShell:

```powershell
python agensi-skill/build.py
```

Run the pack tests:

Linux/macOS:

```bash
cd agensi-skill
python3 -m pytest -q
```

Windows PowerShell:

```powershell
cd agensi-skill
python -m pytest -q
```

The ZIP is written to `agensi-skill/dist/`.

The existing CLI in this repository still works for people who bring their own
Apify token. The Agensi pack is separate and uses the buyer's Agensi balance for
tool calls.

## Input conventions

- Actor folder format: `inputs/vendor-actor-name/`
- Example file formats supported:
  - `example-N.json`
  - `NN-short-name.json`

## Output behavior

- Results are written to `results/`
- Each run creates a result file and a manifest for traceability
- Overwrite mode archives previous matching outputs to backup paths

## Troubleshooting

- Missing examples: confirm the folder and filename pattern under `inputs/`
- API failures: verify `APIFY_TOKEN` or `APIFY_API_TOKEN` is available
- Invalid JSON: run with dry-run first
- Windows encoding issues: use the virtualenv Python and UTF-8 files

## More docs

- `docs/CLIENT_OVERVIEW.html`
- `docs/PROJECT_OVERVIEW.md`
- `docs/VISUALIZATION_GUIDE.md`
