Tests, tools, and canonical inputs

Overview

This repository uses a single canonical inputs bundle and a combined test module to keep the test tree minimal and deterministic. Tools have been consolidated into a single entrypoint at `tools/cli.py` so you only need one file in `tools/` to run all utilities.

Note about archived utilities: to reduce clutter the older standalone helper scripts were moved into
`backups/tools_backup/`. `tools/cli.py` implements the same functionality and is the canonical
entrypoint for all dev tooling. Restore any archived script by copying it from
`backups/tools_backup/` back into `tools/` if you need to run it directly.

Key files

- `tools/cli.py` — the single CLI entrypoint for repository tooling. Subcommands include:
  - `merge-inputs` — merge per-input JSON files into `tests/inputs/inputs_bundle.json`
  - `validate-inputs` — validate `jobs.json` references against the bundle
  - `generate-api-payloads` — produce `docs/api_payloads.xlsx` (requires `openpyxl`)
  - `inspect-api-payloads` — print a short preview of `docs/api_payloads.xlsx` (requires `openpyxl`)
  - `populate-examples` — write per-actor example JSONs to `tests/inputs/<actor_slug>/example-<n>.json`
  - `generate-per-actor-excels` — create per-actor workbooks written to `docs/actors/<actor_slug>/<actor_slug>.xlsx`
  - `generate-inputs` — split `tests/inputs/inputs_bundle.json` back into `tests/inputs/*.json`
  - `generate-results` — generate deterministic sample result JSONL files
  - `combined-tests` — run pytest (passes through extra args)

- `tests/inputs/inputs_bundle.json` — canonical mapping of input keys -> JSON payloads. This file is created/updated by `tools/cli.py merge-inputs`.
- `tests/test_combined_all_tests.py` — the single pytest-discoverable test module containing merged unit tests.
- `tests/conftest.py` — contains fixtures used by tests. The session-scoped fixture `ensure_inputs_from_bundle` will (temporarily) recreate `tests/inputs/*.json` files from the bundle when tests run so tests expecting physical files remain compatible.

Additional artifacts
- `docs/actors_catalog.json` and `docs/ACTORS_CATALOG.md` — a generated per-actor catalog and markdown index including curated example payloads.
- Per-actor Excel files: `docs/actors/<actor_slug>/<actor_slug>.xlsx` — optional workbooks containing parameter sheets and JSON examples for stakeholder review.

Why this layout

- Keeps tooling discoverable while minimizing the number of files in `tools/` (only `tools/cli.py` required).
- Allows you to delete archived originals (for example `archive/tools/*`) without losing functionality; all functionality is implemented inside `tools/cli.py`.
- Keeps tests deterministic and offline-friendly by using a fake Apify client fixture and streaming for large datasets.

Quick usage

PowerShell examples (run from the repo root):

```powershell
cd 'c:\Users\abdulmalik\Desktop\clients repo\Apify_Handler'

# Merge per-input JSON files into the canonical bundle
python tools/cli.py merge-inputs

# Generate a small deterministic results file
python tools/cli.py generate-results --name smoke --count 3

# Split the bundle back into per-file inputs
python tools/cli.py generate-inputs

# Generate API payloads spreadsheet (requires openpyxl)
  python tools/cli.py generate-api-payloads
  # Populate example inputs for an actor (writes to tests/inputs/<actor_slug>/)
  python tools/cli.py populate-examples --actor apify__instagram-scraper --count 3

# Run tests (passes through extra pytest args)
python tools/cli.py combined-tests -k some_test_marker
```

New flags and helpers

- Merge from a staging folder without moving files:

```powershell
python tools/cli.py merge-inputs --source-dir staging\inputs
```

- Avoid accidental overwrites: auto-rename colliding keys

```powershell
python tools/cli.py merge-inputs --auto-rename
```

- Clean per-file inputs (keeps `inputs_bundle.json`):

```powershell
# preview
python tools/cli.py clean-inputs --dry-run

# actually delete (requires bundle present and non-empty)
python tools/cli.py clean-inputs --force
```

Notes
- `merge-inputs` now preserves existing bundle keys by default. If you want to rebuild from files only, pass `--no-preserve-existing`.
- Use `--source-dir` to point to a staging folder so you don't have to move client files into `tests/inputs/` before merging.

Notes on deleting archives

- `tools/cli.py` contains working implementations of all subcommands. If you have an `archive/tools/` directory with older versions, you can delete it at any time — the CLI will continue to work.
- If you previously used thin wrappers in `tools/` that delegated to archived scripts, those wrappers have been removed and replaced by this single CLI.

CI recommendations

- Add a CI job that runs the following steps:
  1. Check out code
  2. (Optional) `python tools/cli.py validate-inputs` to validate `jobs.json` against the bundle
  3. `python -m pip install -r requirements.txt` (if you have one) or `pip install openpyxl` if you need Excel generation
  4. `python tools/cli.py combined-tests`

Smoke tests I ran

- `python tools/cli.py merge-inputs` — created/updated `tests/inputs/inputs_bundle.json` from per-file inputs
- `python tools/cli.py generate-results --name smoke --count 3` — wrote `outputs/smoke_results.jsonl` with 3 items
- `python tools/cli.py generate-inputs` — expanded the bundle back into `tests/inputs/*.json` files

If you'd like, I can add a simple CI workflow (GitHub Actions) that runs `validate-inputs` and `combined-tests` on PRs. I can also add a short smoke test suite that checks a few CLI commands run successfully and include that in CI.

If you want me to delete the `archive/tools/` directory now, I can do that as a follow-up.

