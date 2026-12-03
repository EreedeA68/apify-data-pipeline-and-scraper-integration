"""Single CLI entrypoint exposing repository tooling as subcommands.

Usage examples:
  python tools/cli.py validate-inputs
  python tools/cli.py generate-api-payloads
  python tools/cli.py inspect-api-payloads
  python tools/cli.py generate-inputs
  python tools/cli.py generate-results --name sample --count 5
  python tools/cli.py combined-tests

This file contains standalone implementations so the archived originals
(`archive/tools/*.py`) may be removed at any time without breaking the CLI.
If an archived version exists and you prefer to run it, pass `--use-archived`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from glob import glob
from typing import Any, Dict
import shutil
from datetime import datetime
from typing import List


REPO_ROOT = Path(__file__).resolve().parent.parent
INPUTS_DIR = REPO_ROOT / 'inputs'
DOCS_DIR = REPO_ROOT / 'docs'
ARCHIVE_TOOLS = REPO_ROOT / 'archive' / 'tools'


def _load_json(path: Path) -> Any:
    with path.open('r', encoding='utf-8') as fh:
        return json.load(fh)


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def run_archived(script_name: str, argv: list[str]) -> int:
    """If an archived tool exists, run it as a script, passing argv.

    Returns script exit code or 2 if archived script missing.
    """
    import runpy
    import os

    arch = ARCHIVE_TOOLS / f"{script_name}.py"
    if not arch.exists():
        print(f"Archived tool not found: {arch}")
        return 2
    # set argv for the archived script
    old_argv = sys.argv
    try:
        sys.argv = [str(arch)] + argv
        runpy.run_path(str(arch), run_name='__main__')
    finally:
        sys.argv = old_argv
    return 0


def _run_dir_matches(run_dir: Path, match_tag: str) -> bool:
    """Return True when run_dir matches match_tag via manifest example or folder name."""
    matches = match_tag in run_dir.name
    manifest_path = run_dir / 'manifest.json'
    if manifest_path.exists():
        try:
            example = _load_json(manifest_path).get('example')
            run_tag = f"example-{example}" if example is not None else 'live'
            matches = run_tag == match_tag
        except Exception:
            pass
    return matches


def archive_matching_run_dirs(dest_dir: Path, match_tag: str, actor_slug: str, backups_root: Path | None = None) -> List[Path]:
    """Move run directories under dest_dir that match match_tag into backups_root/<actor_slug>/.

    A run directory matches through its manifest.json `example` field when present
    (e.g. match_tag "example-1", or "live" for a null example); otherwise the
    folder name is used for backwards compatibility.

    Returns list of new paths for moved directories.
    """
    if backups_root is None:
        backups_root = dest_dir.parent / 'backups_auto'
    moved: List[Path] = []
    backups_actor = backups_root / actor_slug
    backups_actor.mkdir(parents=True, exist_ok=True)

    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    for r in list(dest_dir.iterdir()):
        if r.is_dir() and _run_dir_matches(r, match_tag):
            target = backups_actor / f"{ts}_{r.name}"
            # use shutil.move to preserve contents
            shutil.move(str(r), str(target))
            moved.append(target)

    return moved


def cmd_merge_inputs(args: argparse.Namespace) -> int:
    """Merge all JSON files in `inputs` into single inputs_bundle.json.

    By default this preserves existing keys in the current bundle and updates
    or appends entries from per-file JSONs. Use --preserve-existing False to
    rebuild the bundle from files only.
    """
    if args.use_archived:
        return run_archived('merge_inputs', [])

    INPUTS_DIR.mkdir(parents=True, exist_ok=True)
    bundle_path = INPUTS_DIR / 'inputs_bundle.json'

    # Start from existing bundle if requested
    bundle: Dict[str, Any] = {}
    if args.preserve_existing and bundle_path.exists():
        try:
            bundle = _load_json(bundle_path) or {}
        except Exception as e:
            print('Failed to read existing bundle, starting from empty:', e)
    # Determine source directory for per-file inputs (allows staging folders)
    if getattr(args, 'source_dir', None):
        source_dir = Path(args.source_dir)
        if not source_dir.exists() or not source_dir.is_dir():
            print('Source directory not found:', source_dir)
            return 8
    else:
        source_dir = INPUTS_DIR

    # Iterate files and update bundle
    for p in sorted(source_dir.glob('*.json')):
        # avoid reading the bundle file if source_dir is the inputs dir
        try:
            if p.resolve() == bundle_path.resolve():
                continue
        except Exception:
            pass
        try:
            data = _load_json(p)
        except Exception as e:
            print(f"Skipping {p}: {e}")
            continue

        key = p.stem
        if key in bundle:
            if args.auto_rename:
                # find a unique key
                base = key
                i = 1
                while f"{base}_{i}" in bundle:
                    i += 1
                key = f"{base}_{i}"
                print(f"Renaming {p.name} -> {key} to avoid collision")
            else:
                print(f"Overwriting bundle entry for key: {key}")

        bundle[key] = data

    out = bundle_path
    _write_json(out, bundle)
    print('Wrote', out)
    return 0


def _find_params_keys(obj: Any, keys: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == 'params_key' and isinstance(v, str):
                keys.add(v)
            else:
                _find_params_keys(v, keys)
    elif isinstance(obj, list):
        for item in obj:
            _find_params_keys(item, keys)


def cmd_validate_inputs(args: argparse.Namespace) -> int:
    """Validate that jobs.json references per-job input files (params_file).

    This enforces the per-file inputs workflow. If any job still uses
    `params_key` the validator will report them and return non-zero so they
    can be migrated to `params_file` pointing at `inputs/<key>.json`.
    """
    if args.use_archived:
        return run_archived('validate_inputs', [])

    jobs_path = REPO_ROOT / 'jobs.json'
    if not jobs_path.exists():
        print('jobs.json not found at repository root. Nothing to validate.')
        return 4

    jobs = _load_json(jobs_path)
    missing_files: list[tuple[str, str]] = []
    params_key_entries: list[tuple[str, str]] = []

    for job_name, job in (jobs.items() if isinstance(jobs, dict) else []):
        if isinstance(job, dict):
            if 'params_file' in job:
                p = Path(job['params_file'])
                if not p.is_absolute():
                    p = REPO_ROOT / job['params_file']
                if not p.exists():
                    missing_files.append((job_name, str(p)))
            elif 'params_key' in job:
                params_key_entries.append((job_name, str(job.get('params_key'))))
            else:
                missing_files.append((job_name, 'no params_file specified'))
        else:
            missing_files.append((str(job_name), 'invalid job entry (not an object)'))

    if params_key_entries:
        print('Found jobs using legacy "params_key". Migrate them to "params_file":')
        for j, k in params_key_entries:
            print(' -', j, '->', k)
        print('Please run your migration or update jobs.json to use per-file inputs (inputs/*.json).')
        return 6

    if missing_files:
        print('Jobs referencing missing or invalid input files:')
        for j, p in missing_files:
            print(' -', j, '->', p)
        return 5

    print('All jobs reference valid per-job input files.')
    return 0


def cmd_generate_api_payloads(args: argparse.Namespace) -> int:
    if args.use_archived:
        return run_archived('generate_api_payloads', [])

    try:
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter
    except Exception:
        print('openpyxl is required for this command. Install with: pip install openpyxl')
        return 6

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    bundle_path = INPUTS_DIR / 'inputs_bundle.json'
    if not bundle_path.exists():
        print('Inputs bundle not found. Run merge-inputs first.')
        return 3
    bundle = _load_json(bundle_path)

    wb = Workbook()
    default = wb.active
    wb.remove(default)

    for name in sorted(bundle):
        sheet_name = name[:31]
        ws = wb.create_sheet(title=sheet_name)
        data = bundle[name]
        ws.append(['Parameter', 'Type', 'Example'])
        if isinstance(data, dict):
            for key, val in data.items():
                t = type(val).__name__
                example = json.dumps(val, ensure_ascii=False) if isinstance(val, (dict, list)) else str(val)
                ws.append([key, t, example])
        else:
            ws.append(['<payload>', type(data).__name__, json.dumps(data, ensure_ascii=False)])

        start_row = ws.max_row + 2
        ws.cell(row=start_row, column=1, value='Sample JSON (pretty printed)')
        sample_text = json.dumps(data, ensure_ascii=False, indent=2)
        for i, line in enumerate(sample_text.splitlines(), start=1):
            ws.cell(row=start_row + i, column=1, value=line)

        for col in range(1, 4):
            max_length = 0
            col_letter = get_column_letter(col)
            for cell in ws[col_letter]:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = min(max(50, max_length + 2), 100)

    out_xlsx = DOCS_DIR / 'api_payloads.xlsx'
    wb.save(out_xlsx)
    print('Wrote', out_xlsx)
    return 0


def cmd_inspect_api_payloads(args: argparse.Namespace) -> int:
    if args.use_archived:
        return run_archived('inspect_api_payloads', [])

    try:
        from openpyxl import load_workbook
    except Exception:
        print('openpyxl is required for this command. Install with: pip install openpyxl')
        return 6

    wb_path = DOCS_DIR / 'api_payloads.xlsx'
    if not wb_path.exists():
        print('Workbook not found:', wb_path)
        return 7
    wb = load_workbook(wb_path)
    print('Workbook:', wb_path)
    print('Sheets:')
    for name in wb.sheetnames:
        print('- ' + name)
        ws = wb[name]
        rows = []
        for row in ws.iter_rows(values_only=True):
            if any(cell is not None and str(cell).strip() != '' for cell in row):
                rows.append(row)
            if len(rows) >= 3:
                break
        for r in rows:
            print('   ', r)
    print('\nDone')
    return 0


def cmd_generate_inputs(args: argparse.Namespace) -> int:
    if args.use_archived:
        return run_archived('generate_inputs', [])

    bundle_path = INPUTS_DIR / 'inputs_bundle.json'
    if not bundle_path.exists():
        print('Bundle not found. Run merge-inputs first.')
        return 3
    bundle = _load_json(bundle_path)
    INPUTS_DIR.mkdir(parents=True, exist_ok=True)
    for k, v in bundle.items():
        out = INPUTS_DIR / f"{k}.json"
        _write_json(out, v)
        print('Wrote', out)
    return 0


def cmd_clean_inputs(args: argparse.Namespace) -> int:
    """Delete per-file JSONs in `inputs/` except `inputs_bundle.json`.

    Safety: requires the bundle to exist and be non-empty unless --force is used.
    Use --dry-run to preview files that would be deleted.
    """
    bundle_path = INPUTS_DIR / 'inputs_bundle.json'
    if not bundle_path.exists():
        print('Bundle not found. Aborting clean.')
        return 3

    bundle = _load_json(bundle_path) or {}
    files = sorted([p for p in INPUTS_DIR.glob('*.json') if p.name != 'inputs_bundle.json'])
    if not files:
        print('No per-file inputs found to delete.')
        return 0

    if args.dry_run:
        print('Would delete:')
        for p in files:
            print(' -', p)
        return 0

    # only allow delete if bundle non-empty or --force explicitly provided
    if not bundle and not args.force:
        print('Bundle is empty. Refusing to delete per-file inputs without --force.')
        return 10

    if not args.force:
        print('Pass --force to actually delete the files. Use --dry-run to preview.')
        return 0

    # proceed to delete
    deleted = 0
    for p in files:
        try:
            p.unlink()
            deleted += 1
            print('Deleted', p)
        except Exception as e:
            print('Failed to delete', p, e)

    print(f'Deleted {deleted} files')
    return 0


def cmd_generate_results(args: argparse.Namespace) -> int:
    if args.use_archived:
        return run_archived('generate_results', [])

    out_dir = REPO_ROOT / 'outputs'
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or 'results'
    count = int(args.count or 10)
    out_path = out_dir / f"{name}_results.jsonl"
    with out_path.open('w', encoding='utf-8') as fh:
        for i in range(count):
            item = {'id': f'{name}-{i}', 'index': i}
            fh.write(json.dumps(item, ensure_ascii=False) + '\n')
    print('Wrote', out_path)
    return 0


def cmd_populate_examples(args: argparse.Namespace) -> int:
    """Populate per-actor example JSON files under `inputs/<actor_slug>/`.

    Reads `docs/actors_catalog.json` and writes numbered example files.
    """
    if args.use_archived:
        return run_archived('populate_examples', [])

    catalog_path = DOCS_DIR / 'actors_catalog.json'
    if not catalog_path.exists():
        print('Catalog not found:', catalog_path)
        return 3

    try:
        catalog = _load_json(catalog_path) or []
    except Exception as e:
        print('Failed to read catalog:', e)
        return 4

    # build a map slug -> examples
    examples_map = {}
    for entry in catalog:
        slug = entry.get('slug')
        if not slug:
            continue
        examples_map[slug] = entry.get('examples', []) or []

    target_slugs = []
    if args.actor:
        target_slugs = [args.actor]
    else:
        target_slugs = sorted(examples_map.keys())

    written = 0
    for slug in target_slugs:
        exs = examples_map.get(slug, [])
        if not exs:
            print(f'{slug}: no examples found in catalog')
            continue
        out_dir = INPUTS_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        count = int(args.count or len(exs))
        for i, ex in enumerate(exs[:count], start=1):
            out_path = out_dir / f'example-{i}.json'
            if out_path.exists() and not args.force:
                print(f'Skipping existing {out_path} (use --force to overwrite)')
                continue
            if args.dry_run:
                print('Would write', out_path)
            else:
                try:
                    _write_json(out_path, ex)
                    print('Wrote', out_path)
                    written += 1
                except Exception as e:
                    print('Failed to write', out_path, e)

    print(f'Done. Written: {written}')
    return 0


def cmd_combined_tests(args: argparse.Namespace) -> int:
    import subprocess

    cmd = [sys.executable, '-m', 'pytest'] + (args.pytest_args or [])
    print('Running:', ' '.join(cmd))
    return subprocess.run(cmd).returncode


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog='tools/cli.py')
    p.add_argument('--use-archived', action='store_true', help='If set, attempt to run archived implementations')
    sub = p.add_subparsers(dest='cmd')

    merge_p = sub.add_parser('merge-inputs')
    merge_p.add_argument('--preserve-existing', dest='preserve_existing', action='store_true', help='Preserve keys already in the bundle (default)')
    merge_p.add_argument('--no-preserve-existing', dest='preserve_existing', action='store_false', help='Do not preserve existing bundle keys; rebuild from files only')
    merge_p.add_argument('--auto-rename', action='store_true', help='Auto-rename keys on collision instead of overwriting')
    merge_p.add_argument('--source-dir', dest='source_dir', default=None, help='Optional source directory to read per-file inputs from (defaults to inputs/)')
    merge_p.set_defaults(preserve_existing=True)
    # add a convenience command to remove per-file inputs (keeps bundle)
    clean_p = sub.add_parser('clean-inputs')
    clean_p.add_argument('--dry-run', action='store_true', help='Show which per-file inputs would be deleted')
    clean_p.add_argument('--force', action='store_true', help='Actually delete per-file inputs (requires bundle present and non-empty)')
    sub.add_parser('validate-inputs')
    sub.add_parser('generate-api-payloads')
    sub.add_parser('inspect-api-payloads')
    sub.add_parser('generate-inputs')

    genres = sub.add_parser('generate-results')
    genres.add_argument('--name')
    genres.add_argument('--count', type=int, default=10)

    ctests = sub.add_parser('combined-tests')
    ctests.add_argument('pytest_args', nargs='*', help='Extra args passed to pytest')

    pop = sub.add_parser('populate-examples')
    pop.add_argument('--actor', help='Actor slug to populate (defaults to all)')
    pop.add_argument('--count', type=int, help='Number of examples to write per actor (defaults to catalog count)')
    pop.add_argument('--force', action='store_true', help='Overwrite existing example files')
    pop.add_argument('--dry-run', action='store_true', help='Show files that would be written')

    args = p.parse_args(argv)
    if args.cmd is None:
        p.print_help()
        return 1

    # dispatch
    if args.cmd == 'merge-inputs':
        return cmd_merge_inputs(args)
    if args.cmd == 'clean-inputs':
        return cmd_clean_inputs(args)
    if args.cmd == 'validate-inputs':
        return cmd_validate_inputs(args)
    if args.cmd == 'generate-api-payloads':
        return cmd_generate_api_payloads(args)
    if args.cmd == 'inspect-api-payloads':
        return cmd_inspect_api_payloads(args)
    if args.cmd == 'generate-inputs':
        return cmd_generate_inputs(args)
    if args.cmd == 'generate-results':
        return cmd_generate_results(args)
    if args.cmd == 'combined-tests':
        return cmd_combined_tests(args)
    if args.cmd == 'populate-examples':
        return cmd_populate_examples(args)

    print('Unknown command')
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
