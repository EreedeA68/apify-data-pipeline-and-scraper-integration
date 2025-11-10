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
  ````markdown
  Tests, tools, and developer documentation

  Overview

  This repository now prefers a per-file inputs workflow (editable example JSONs per actor) for development and interactive testing. The legacy single-file "bundle" (`tests/inputs/inputs_bundle.json`) is still supported for CI determinism and compatibility, but per-actor example files are the recommended day-to-day approach.

  All tooling is consolidated in a single entrypoint at `tools/cli.py`.

  Note about archived utilities: older standalone helper scripts were moved into `backups/tools_backup/`. `tools/cli.py` implements the supported functionality; restore any archived script by copying it back from the backup folder if you have a special need.

  Key files

  - `tools/cli.py` — the single CLI entrypoint for repository tooling. Important subcommands include:
    - `populate-examples` — write curated per-actor example JSONs to `tests/inputs/<actor_slug>/example-<n>.json`
    - `generate-per-actor-excels` — create optional per-actor workbooks under `docs/actors/<actor_slug>/`
    - `validate-inputs` — schema checks for inputs and job references
    - `merge-inputs` / `generate-inputs` — legacy helpers to combine or split a canonical bundle (see compatibility notes)
    - `generate-results` — generate deterministic sample result JSON/JSONL files for local testing
    - `combined-tests` — run pytest (passes through extra args)

  - `tests/inputs/` — primary location for per-file examples. Prefer `tests/inputs/<actor_slug>/example-<n>.json` for live testing and iterative edits.
  - `jobs.json` — canonical job registry mapping friendly `job_name` → `actor_id` + `params_file` (path to a JSON under `tests/inputs/`).
  - `run.py` — unified runner. It supports `--example <n>` to pick a per-actor example file and implements safe overwrite/backup behavior for per-example saved results.
  - `tests/conftest.py` — contains fixtures used by tests. For CI compatibility a session-scoped fixture `ensure_inputs_from_bundle` will (temporarily) recreate `tests/inputs/*.json` files from `tests/inputs/inputs_bundle.json` if that bundle is present.

  Additional artifacts

  - `docs/actors_catalog.json` and `docs/ACTORS_CATALOG.md` — a generated per-actor catalog and markdown index including curated example payloads and allowed enum values.
  - Per-actor Excel files (optional): `docs/actors/<actor_slug>/<actor_slug>.xlsx` — stakeholder-friendly workbooks with parameter sheets and JSON examples.

  Why this layout

  - Per-file examples make iterative testing fast and reduce accidental large-batch changes.
  - The runner and rerun helpers are written to work directly with per-example files and to save timestamped audit copies in `results/`.
  - The bundle remains an option for CI determinism and for teams that prefer a single-file source — but it's not required for local development.

  Quick usage (PowerShell)

  ```powershell
  cd 'c:\Users\abdulmalik\Desktop\clients repo\Apify_Handler'

  # Generate curated example inputs for an actor
  python tools/cli.py populate-examples --actor <actor_slug> --count 5

  # Run a single example interactively and tee logs (recommended for debugging)
  setx APIFY_TOKEN "<your_token>"
  python run.py run --job <job_name> --example 2 --overwrite --dir results 2>&1 | Tee-Object -FilePath .\logs\interactive\<actor_slug>_example-2.log

  # Run the mapped job (uses params_file from jobs.json)
  python run.py run --job "<job_name>" --dir results

  # (Legacy) Merge per-input JSON files into the canonical bundle
  python tools/cli.py merge-inputs --source-dir tests/inputs

  # (Legacy) Split the bundle back into per-file inputs
  python tools/cli.py generate-inputs

  # Run tests
  python tools/cli.py combined-tests -k some_test_marker
  ```

  New flags and helpers

  - `--source-dir` for `merge-inputs` to merge from a staging folder without moving files
  - `--auto-rename` / collision-avoidance for `merge-inputs`
  - `clean-inputs --dry-run` / `--force` — preview or delete per-file inputs (keeps `inputs_bundle.json` when desired)

  Notes on CI

  - For most CI setups you can run `validate-inputs` and `combined-tests`. If your CI expects the per-file inputs to exist, either commit them or keep `tests/inputs/inputs_bundle.json` in the repo so the fixture can recreate per-file JSONs during the test session.

  Notes on deleting archives

  - `tools/cli.py` provides the supported implementations of the various utilities. The `archive/tools/` directory can be removed once you're comfortable the CLI covers your needs.

  If you'd like, I can add a GitHub Actions workflow that runs `validate-inputs` and `combined-tests` on PRs, plus a small smoke job that exercises `populate-examples` and a single `run.py` invocation.

  ````

