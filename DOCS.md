# Developer Docs

This file describes tooling, test behavior, and compatibility notes for Apify_Handler.

## Tooling entrypoint

All supported maintenance utilities are exposed through:

- tools/cli.py

Primary subcommands include:

- populate-examples
- validate-inputs
- generate-results
- generate-per-actor-excels
- merge-inputs
- generate-inputs
- combined-tests

## Inputs model

Recommended day-to-day workflow uses per-file examples:

- inputs/<actor_slug>/example-N.json
- inputs/<actor_slug>/NN-descriptor.json

Legacy bundle compatibility remains available through:

- inputs/inputs_bundle.json

Related helper commands:

- merge-inputs: consolidate per-file inputs into bundle
- generate-inputs: split bundle into per-file inputs

## Runner behavior

run.py supports:

- mapped job execution with --job
- example selection with --example
- direct file execution with --input_json
- validation-only runs via --dry-run
- interactive menu when no args are provided

## Results and manifests

Run artifacts are saved under results/ with actor-specific paths and manifests to keep runs auditable.

Overwrite behavior archives prior matching outputs instead of blind deletion.

## Tests

- Test framework: pytest
- Combined suite file: tests/test_combined_all_tests.py
- Shared fixtures: tests/conftest.py

Compatibility fixture note:

- If inputs/inputs_bundle.json exists, fixtures can reconstruct expected per-file test inputs during test session.

## Optional generated artifacts

- docs/actors_catalog.json
- docs/ACTORS_CATALOG.md
- docs/actors/<actor_slug>/<actor_slug>.xlsx

## Typical local workflow

```powershell
cd "c:\Users\abdulmalik\Desktop\clients repo\Apify_Handler"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python run.py actors
```

## Archive notes

Older standalone utility scripts may exist under backups/tools_backup/.

Use tools/cli.py as the canonical interface unless you intentionally need a historical script variant.
