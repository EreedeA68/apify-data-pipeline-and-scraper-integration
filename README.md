Scalable Apify Task RunnerThis framework provides a scalable and configurable way to run and manage Apify scraping jobs. Instead of hard-coding actor IDs and inputs, all tasks are defined in simple JSON files, allowing you to add, remove, or modify scraping jobs without touching the core Python code.How It Works: The 3-Step ProcessThe entire workflow is designed to be simple and repeatable:Configure: Define the specific arguments for your scraper (e.g., search terms, location) in a dedicated JSON file inside the inputs/ folder.Register: Link a human-readable name (like "Scrape Yelp for Restaurants") to your configuration file and an action (like "run a scraper") in the main tasks.json file.Execute: Run the task from your terminal using the name you just registered.Project Structure.
├── inputs/               # Directory for all scraper-specific argument files
│   ├── README.md         # Documentation on how to create input files
│   └── ... (your .json parameter files)
```markdown
Apify_Handler — Task runner and test utilities for Apify actors

This repository contains a small Python framework and utilities to run Apify actors (scrapers) using JSON-configured inputs and a job-mapping file. It also includes test helpers and local generators so you can develop and validate runs without calling the real Apify API.

Highlights
- Primary runtime mapping: `jobs.json` — maps friendly job names to an actor id and an input file.
- CLI entry point: `run.py` — unified runner supporting mapped jobs and direct actor runs.
- Test helpers: `tests/conftest.py` provides a `mock_apify_client` fixture (FakeApifyClient) so tests run offline and deterministically.
- Dev tools: `tools/generate_inputs.py` and `tools/generate_results.py` help create or split inputs and produce deterministic fake results for development.

Quick start
1) Install dependencies (recommended in a venv):

```powershell
pip install apify-client python-dotenv pytest
```

2) Set your API token (for live runs) in `.env` in the repo root — either `APIFY_TOKEN` or `APIFY_API_TOKEN` are accepted:

```text
APIFY_TOKEN="your_secret_api_token_here"
```

3) Run a mapped job (preferred):

```powershell
python run.py run --job "<job_name>" --dir results
```

4) Run a direct actor run (alternate mode):

```powershell
python run.py run --actor_id apify/some-actor --input_json tests/inputs/input_01.json --dir results
```

Jobs mapping (`jobs.json`)
 - `jobs.json` is the canonical registry used by `run.py`. Each entry maps a friendly `job_name` to an `actor_id` and `params_file` (path to a JSON payload in `tests/inputs/` or elsewhere). Example entry:

```json
{
  "job_scraper_sf": {
    "actor_id": "apify/instagram-scraper",
    "params_file": "tests/inputs/input_01_instagram_hashtag.json"
  }
}
```

Inputs
- Inputs live under `tests/inputs/` as individual JSON files (we keep them there for easy editing and test parametrization).
- Optional: `tools/generate_inputs.py` can merge/split a canonical bundle (`tests/inputs_bundle.json`) if you prefer a single-file source of truth.

Tests and fixtures
- The test suite uses pytest. `tests/conftest.py` provides the `mock_apify_client` fixture which monkeypatches the wrapper to use a `FakeApifyClient` (no network calls).
- To run the tests:

```powershell
pytest -q
```

- If you want lighter CI, keep a small smoke test and mark the larger, parametrized tests with `@pytest.mark.slow` so they run manually or on-demand.

Developer tools
- `tools/generate_results.py` — creates deterministic fake result JSONs for inputs referenced in `jobs.json` (useful for local testing without network).
- `tools/generate_inputs.py` — helpers to generate or split input bundles (optional).

Legacy files and cleanup notes
- This project previously used `tasks.json` and contains an older `Apify_Handler-claude-revision/` directory with generators and docs that reference `tasks.json`.
- We now standardize on `jobs.json`. If you plan to remove `tasks.json` or the `claude-revision/` folder, back them up first. See `backups/` where the original README is stored.

Safe removal checklist (recommended before deleting legacy files):
1. Back up files: copy `tasks.json`, `Apify_Handler-claude-revision/`, and any long `results/` artifacts into `backups/removed_files/<timestamp>/`.
2. Search for references: `Select-String -Path . -Pattern 'tasks.json' -SimpleMatch -List` and update scripts/docs.
3. Update scripts to use `jobs.json` or archive the old scripts with a clear deprecation note.

Notes on tests you may want to delete
- `tests/test_all_inputs.py` and `tests/test_inputs.py` exercised many input variants. If you remove them, consider keeping at least a small smoke test that covers the main run path (the FakeApifyClient fixture in `conftest.py` makes that easy).

Where to look next
- Runtime wrapper: `apify_wrapper.py`
- CLI: `run.py`
- Jobs mapping: `jobs.json`
- Inputs: `tests/inputs/`
- Dev tools: `tools/`
- Tests & fixtures: `tests/` (see `conftest.py`)

Contact / changes
If you'd like me to:
- backup and remove legacy files, I can prepare a branch with the removals and run tests locally, or
- replace long parametrized tests with a small smoke test and archive the originals.

Pick the action you want and I will prepare the backups and edits.

```
