#!/usr/bin/env python3
"""
Generate one Excel workbook per actor containing parameter docs and multiple example payloads.

Writes files to: docs/actors/<slug>/<slug>.xlsx

Usage:
  python tools/generate_per_actor_excels.py --dry-run
  python tools/generate_per_actor_excels.py --apply

This script prefers to use openpyxl (pure Python). If it's missing, it will
attempt to use pandas as a fallback (and require openpyxl for Excel writing).
"""
from pathlib import Path
import json
import argparse
import datetime
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs' / 'actors_catalog.json'
ACTORS_DIR = ROOT / 'docs' / 'actors'
OUT_DIR = ACTORS_DIR


def load_catalog():
    if not CATALOG.exists():
        raise SystemExit(f'Catalog not found: {CATALOG}')
    return json.loads(CATALOG.read_text(encoding='utf-8'))


def collect_param_keys(examples):
    keys = []
    for ex in examples:
        if isinstance(ex, dict):
            for k in ex.keys():
                if k not in keys:
                    keys.append(k)
    return keys


def synthesize_examples(examples, desired=6):
    """Produce up to `desired` example dicts by merging and varying provided examples.
    This helps ensure examples exercise multiple parameters instead of minimal single-field examples.
    """
    norm = [e for e in examples if isinstance(e, dict)]
    out = []
    if not norm:
        return out
    # Start with provided examples (unique)
    seen = set()
    import json as _json
    for e in norm:
        try:
            key = _json.dumps(e, sort_keys=True, ensure_ascii=False, default=str)
        except Exception:
            key = str(e)
        if key not in seen:
            out.append(e.copy())
            seen.add(key)
        if len(out) >= desired:
            return out[:desired]

    # Then produce merged combos: rolling-merge of examples to combine fields
    i = 0
    while len(out) < desired and i < len(norm):
        base = norm[i].copy()
        for j in range(i+1, len(norm)):
            for k, v in norm[j].items():
                if k not in base or (isinstance(base.get(k), (str, int, float)) and base.get(k) == ''):
                    base[k] = v
        try:
            key = _json.dumps(base, sort_keys=True, ensure_ascii=False, default=str)
        except Exception:
            key = str(base)
        if key not in seen:
            out.append(base)
            seen.add(key)
        i += 1

    # If still short, clone and tweak numeric/string limits to create variants
    idx = 0
    while len(out) < desired:
        src = norm[idx % len(norm)].copy()
        for k, v in list(src.items()):
            if isinstance(v, int):
                src[k] = max(1, v // (2 + (idx % 3)))
            elif isinstance(v, str) and len(v) > 0 and len(v) < 60:
                src[k] = v + f"_{idx}"
        try:
            key = _json.dumps(src, sort_keys=True, ensure_ascii=False, default=str)
        except Exception:
            key = str(src)
        if key not in seen:
            out.append(src)
            seen.add(key)
        idx += 1

    return out[:desired]


def pretty_json(obj):
    import json as _json
    return _json.dumps(obj, indent=2, ensure_ascii=False)


def compact_json(obj):
    import json as _json
    try:
        return _json.dumps(obj, separators=(',', ':'), ensure_ascii=False)
    except Exception:
        return str(obj)


def try_import_openpyxl():
    try:
        import openpyxl
        return True
    except Exception:
        return False


def write_with_openpyxl(path, meta, parameters, examples, json_examples):
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    # Metadata sheet
    meta_sheet = wb.active
    meta_sheet.title = 'Metadata'
    meta_sheet.append(['actor_id', meta.get('actor_id')])
    meta_sheet.append(['slug', meta.get('slug')])
    meta_sheet.append(['job_keys', ','.join(meta.get('jobs', []))])
    meta_sheet.append(['generated_at', datetime.datetime.utcnow().isoformat() + 'Z'])
    meta_sheet.append(['source', meta.get('source', 'actors_catalog.json')])

    # Parameters sheet
    params = wb.create_sheet('Parameters')
    params.append(['parameter', 'type', 'required', 'default', 'description', 'example_values'])
    for p in parameters:
        ptype = ''
        ex_vals = []
        for e in examples:
            if isinstance(e, dict) and p in e:
                ex_vals.append(str(e.get(p)))
                if ptype == '':
                    ptype = type(e.get(p)).__name__
        params.append([p, ptype, '', '', '', '; '.join(ex_vals[:3])])

    # Examples table (compact JSON for nested fields)
    ex_sheet = wb.create_sheet('Examples')
    header = list(parameters)
    ex_sheet.append(header)
    for e in examples:
        if not isinstance(e, dict):
            continue
        row = [e.get(k, '') for k in header]
        safe_row = [compact_json(v) if isinstance(v, (dict, list)) else v for v in row]
        ex_sheet.append(safe_row)

    # JSON Examples: pretty-printed JSON in one wrapped cell per example
    json_sheet = wb.create_sheet('JSON Examples')
    json_sheet.append(['example_index', 'pretty_json'])
    from openpyxl.styles import Alignment
    for i, je in enumerate(json_examples, start=1):
        pj = pretty_json(je) if isinstance(je, (dict, list)) else str(je)
        json_sheet.append([i, pj])
        cell = json_sheet.cell(row=json_sheet.max_row, column=2)
        cell.alignment = Alignment(wrap_text=True)
        # increase row height for readability
        try:
            json_sheet.row_dimensions[json_sheet.max_row].height = 120
        except Exception:
            pass

    # autosize some columns (best-effort)
    for sheet in [params, ex_sheet, json_sheet]:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                try:
                    v = str(cell.value) if cell.value is not None else ''
                except Exception:
                    v = ''
                if len(v) > max_len:
                    max_len = len(v)
            adjusted_width = min(60, max(10, max_len + 2))
            sheet.column_dimensions[col_letter].width = adjusted_width

    wb.save(path)


def generate(dry_run=True):
    catalog = load_catalog()
    planned = []
    for entry in catalog:
        slug = entry.get('slug')
        actor_id = entry.get('actor_id') or slug
        examples = entry.get('examples', []) or []
        # ensure examples are JSON-like: if strings, try to parse
        norm_examples = []
        for ex in examples:
            if isinstance(ex, str):
                try:
                    norm_examples.append(json.loads(ex))
                except Exception:
                    norm_examples.append(ex)
            else:
                norm_examples.append(ex)

        param_keys = collect_param_keys(norm_examples)
        # fall back: if no param keys, try reading a schema field
        if not param_keys:
            schema = entry.get('schema') or entry.get('parameters')
            if isinstance(schema, dict):
                param_keys = list(schema.keys())

        if not param_keys and norm_examples:
            # if example is dict-like and only one, use its keys
            for ex in norm_examples:
                if isinstance(ex, dict):
                    param_keys = list(ex.keys())
                    break

        # synthesize richer examples (up to 6)
        used_examples = synthesize_examples(norm_examples, desired=6) if norm_examples else []

        out_dir = OUT_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f'{slug}.xlsx'
        planned.append((slug, out_path, len(param_keys), len(used_examples)))
        if not dry_run:
            # write workbook
            if not try_import_openpyxl():
                raise SystemExit('openpyxl is required to write Excel files. Please pip install openpyxl')
            meta = {'actor_id': actor_id, 'slug': slug, 'jobs': entry.get('jobs', []), 'source': str(CATALOG)}
            write_with_openpyxl(out_path, meta, param_keys, used_examples, used_examples)

    return planned


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument('--dry-run', action='store_true', help='Show planned files, do not write')
    g.add_argument('--apply', action='store_true', help='Write files')
    args = p.parse_args()
    dry = not args.apply
    planned = generate(dry_run=dry)
    for slug, path, nparams, nex in planned:
        if dry:
            print(f'{slug}: will write {path} (params: {nparams}, examples: {nex})')
        else:
            print(f'{slug}: wrote {path} (params: {nparams}, examples: {nex})')


if __name__ == '__main__':
    main()
