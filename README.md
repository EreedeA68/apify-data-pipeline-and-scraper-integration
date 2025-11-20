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

# Apify_Handler  
A simple runner for testing Apify actors locally using clean, per-file JSON inputs.

This tool makes it easy to:
- List available actors  
- View example input files  
- Run actors with local JSON inputs  
- Validate inputs with `--dry-run`  
- Save results automatically under `results/`  

It’s built to be straightforward for clients and fast for developers.

---

## 🚀 Quick Start (Windows PowerShell)

### 1. Create virtual environment & install dependencies
```powershell
cd "C:\Users\abdulmalik\Desktop\clients repo\Apify_Handler"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. (Optional) Run tests
```powershell
python -m pytest -q
```

---

## 📁 Input Examples (Recommended Workflow)

Each actor has its own folder:

```
inputs/<vendor>-<actor-name>/
```

Example files use numeric prefixes:

```
01-natgeo.json
02-keyword-search.json
```

This keeps examples easy to review and consistent.

### Auto-generate example files
```powershell
python tools/cli.py populate-examples --actor apify-facebook-posts-scraper --count 3
```

---

## 🔧 Common Commands

### List actors
```powershell
python run.py actors
```

### List example files for an actor
```powershell
python run.py examples apify-facebook-posts-scraper
```

### Run a job from `jobs.json`
```powershell
python run.py run --job instagram_hashtag_scrape --example 4
```

### Run directly with a JSON file
```powershell
python run.py run --actor_id apify/facebook-posts-scraper --input_json inputs/apify-facebook-posts-scraper/01-natgeo.json
```

### Dry-run (validate without calling Apify)
```powershell
python run.py run --job instagram_hashtag_scrape --example 4 --dry-run
```

---

## 🔑 Authentication

Set your Apify API token (required for live API calls):

```powershell
setx APIFY_TOKEN "your_token_here"
```

Restart your terminal after setting it.

---

## 📊 Results

Each run creates a results folder:

```
results/<actor>/<timestamp>/result.json
results/<actor>/<timestamp>/manifest.json
```

If you use `--overwrite`, older results are automatically archived under:

```
results/backups_auto/<actor>/
```

---

## 🖥 Interactive Mode

Run the script with no arguments:

```powershell
python run.py
```

An interactive menu will let you:
1. Choose a job  
2. Choose an example  
3. Run it  

(Current mode exits after one run. A looped version can be added easily — just ask.)

---

## 🛠 Troubleshooting

- **Examples not showing?**  
  Ensure the folder name matches `inputs/<vendor>-<actor-name>/`.

- **API calls failing?**  
  Confirm `APIFY_TOKEN` is set.

- **JSON errors?**  
  Try `--dry-run` to validate before running live.

- **Encoding problems on Windows?**  
  Make sure you're running the virtualenv Python and saving files in UTF-8.

---

## 📝 Maintainers

Recommended CI tasks:
- `pytest`  
- `python run.py actors`  
- `python run.py examples <known-actor>`  

Archived migration helpers live in Git history under the old `scripts/` folder.

- List available actor folders:

```powershell
python run.py actors
```

 - List example files for an actor (use the vendor-preserving folder name):

```powershell
python run.py examples apify-facebook-posts-scraper
```

- Run a job by job name (uses the `jobs.json` mapping).

  Recommended, user-friendly form: use the job key from `jobs.json` and an example index. The runner will prefer per-actor example files (both `example-<n>.json` and `01-...` numeric prefixes are supported).

```powershell
# Mapped job (job key defined in jobs.json) using example index
python run.py run --job instagram_hashtag_scrape --example 4
```

Notes:
- `--job <name>`: `<name>` is the job key defined in `jobs.json` (e.g., `instagram_hashtag_scrape`).
- When `--example N` is provided, the runner looks under the resolved `inputs/<actor-folder>/` for `example-N.json` or `NN-*.json` (numeric-prefixed) and uses that file automatically.

- Quick shorthand (direct actor run) remains available for power users who prefer a one-liner:

```powershell
# Shorthand: actor id + example index (convenient for quick local runs)
python run.py apify/facebook-posts-scraper example 1
```

- Dry-run (validate & preview without contacting Apify):

```powershell
python run.py run --job instagram_hashtag_scrape --example 4 --dry-run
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
