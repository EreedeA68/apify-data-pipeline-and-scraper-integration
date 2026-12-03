"""Shared helpers for the Agensi skill pack.

This file is not shipped on its own. build.py inlines it into each generated
script under pack/<skill>/scripts/.
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def utc_now():
    """Return a compact UTC timestamp such as 2026-12-03T10:15:00Z."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace('+00:00', 'Z')
    )


def load_raw(path):
    """Load a JSON result from a file path, or from stdin when path is '-'."""
    if path == '-':
        text = sys.stdin.read()
        source = '<stdin>'
    else:
        raw_path = Path(path)
        try:
            text = raw_path.read_text(encoding='utf-8')
        except OSError as exc:
            raise ValueError(f'Could not read raw input: {exc}') from exc
        source = str(raw_path)

    if not text.strip():
        raise ValueError('Raw input is empty.')

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f'Malformed JSON input: {exc}') from exc

    return data, source


def extract_records(data):
    """Return the record list from a JSON array or a single-array envelope."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        list_values = [value for value in data.values() if isinstance(value, list)]
        if len(list_values) == 1:
            return list_values[0]
    raise ValueError(
        'Expected a JSON array or an object containing exactly one array of records.'
    )


def map_record(record, field_map):
    """Map one raw record to the normalized schema described by field_map."""
    if not isinstance(record, dict):
        raise ValueError('Each record must be a JSON object.')

    mapped = {}
    for target, candidates in field_map.items():
        if isinstance(candidates, str):
            candidates = (candidates,)
        mapped[target] = None
        for key in candidates:
            if key in record and record[key] not in (None, ''):
                mapped[target] = record[key]
                break
    return mapped


def text_key(value):
    """Normalize text for duplicate detection."""
    return ' '.join(str(value or '').strip().lower().split())


def as_number(value):
    """Best-effort numeric conversion; non-numeric values become 0."""
    if isinstance(value, bool):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(',', '').strip())
    except (TypeError, ValueError):
        return 0.0


def flatten_record(record):
    """Return a copy of a record with dict/list values serialized for CSV."""
    flattened = {}
    for key, value in record.items():
        if isinstance(value, (dict, list)):
            flattened[key] = json.dumps(value, ensure_ascii=False, sort_keys=True)
        else:
            flattened[key] = value
    return flattened


def write_outputs(
    rows,
    output_dir,
    skill,
    tool_ids,
    params,
    cost_estimate,
    input_count,
    extra_counts=None,
):
    """Write results.csv, results.json, manifest.json and append run history."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results_json = out_dir / 'results.json'
    results_json.write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )

    results_csv = out_dir / 'results.csv'
    if rows:
        headers = sorted({key for row in rows for key in row})
        with results_csv.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=headers, extrasaction='ignore')
            writer.writeheader()
            for row in rows:
                writer.writerow(flatten_record(row))
    else:
        results_csv.write_text('', encoding='utf-8')

    counts = {'input': input_count, 'output': len(rows)}
    if extra_counts:
        counts.update(extra_counts)

    manifest = {
        'skill': skill,
        'tool_ids': list(tool_ids or []),
        'params': params or {},
        'counts': counts,
        'timestamp': utc_now(),
        'cost_estimate': cost_estimate,
        'results_json': str(results_json),
        'results_csv': str(results_csv),
    }
    manifest_path = out_dir / 'manifest.json'
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )

    history_path = Path('agensi-results') / 'history.jsonl'
    history_path.parent.mkdir(parents=True, exist_ok=True)
    with history_path.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False) + '\n')

    return manifest


def parse_params(text):
    """Parse the --params value and require a JSON object."""
    try:
        value = json.loads(text or '{}')
    except json.JSONDecodeError as exc:
        raise ValueError(f'--params must be valid JSON: {exc}') from exc
    if not isinstance(value, dict):
        raise ValueError('--params must be a JSON object.')
    return value


def build_parser(skill, description, configure=None):
    """Build the common CLI parser, optionally extended by a skill."""
    parser = argparse.ArgumentParser(prog=skill, description=description)
    parser.add_argument('raw', help='Path to the raw JSON result, or - for stdin')
    parser.add_argument('output_dir', help='Directory for results and manifest')
    parser.add_argument(
        '--tool-id',
        action='append',
        default=[],
        help='Agensi tool id used for this run (repeatable)',
    )
    parser.add_argument(
        '--params',
        default='{}',
        help='JSON object of tool parameters used for this run',
    )
    parser.add_argument(
        '--cost-estimate',
        type=float,
        default=None,
        help='Estimated tool cost in USD, if known',
    )
    if configure is not None:
        configure(parser)
    return parser


def run_cli(skill, description, processor, configure=None, argv=None):
    """Run a cleanup CLI; processor(records, args) returns (rows, extra_counts)."""
    parser = build_parser(skill, description, configure=configure)
    args = parser.parse_args(argv)

    try:
        params = parse_params(args.params)
        data, _source = load_raw(args.raw)
        records = extract_records(data)
        rows, extra_counts = processor(records, args)
        manifest = write_outputs(
            rows=rows,
            output_dir=args.output_dir,
            skill=skill,
            tool_ids=args.tool_id,
            params=params,
            cost_estimate=args.cost_estimate,
            input_count=len(records),
            extra_counts=extra_counts,
        )
    except Exception as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2

    print(f"Wrote {manifest['counts']['output']} rows to {args.output_dir}")
    return 0
