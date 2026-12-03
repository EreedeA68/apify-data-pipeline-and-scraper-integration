"""Shared helpers for the Agensi skill pack.

This file is not shipped on its own. build.py inlines it into each generated
script under pack/<skill>/scripts/.
"""

import argparse
import csv
import json
import re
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


def extract_records(data, records_key=None):
    """Return the record list from a JSON array or a single-array envelope."""
    if records_key:
        if isinstance(data, dict) and isinstance(data.get(records_key), list):
            return data[records_key]
        raise ValueError(
            f'--records-key {records_key!r} was not found as a JSON array.'
        )
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        list_values = [value for value in data.values() if isinstance(value, list)]
        if len(list_values) == 1:
            return list_values[0]
    raise ValueError(
        'Expected a JSON array or an object containing exactly one array of records. '
        'Use --records-key NAME when the result contains more than one list.'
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
            value = _get_path(record, key)
            if value not in (None, ''):
                mapped[target] = value
                break
    return mapped


def _get_path(record, path):
    """Read a dotted path such as company.name from a record."""
    current = record
    for part in path.split('.'):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def missing_required(row, required):
    """Return True when any required target field is missing or blank."""
    for field in required:
        value = row.get(field)
        if value is None:
            return True
        if isinstance(value, str) and not value.strip():
            return True
    return False


def is_meta_only(record):
    """Return True for a row that contains only the _meta object."""
    return isinstance(record, dict) and set(record.keys()) == {'_meta'}


def get_partial_status(records):
    """Return (partial, message) when any row reports _meta.status == stopped."""
    for record in records:
        if not isinstance(record, dict):
            continue
        meta = record.get('_meta')
        if isinstance(meta, dict) and meta.get('status') == 'stopped':
            return True, meta.get('message') or 'Tool result was stopped.'
    return False, None


def text_key(value):
    """Normalize text for duplicate detection."""
    return ' '.join(str(value or '').strip().lower().split())


class FieldMappingError(Exception):
    """Raised when too many records have no mapped values."""


def raise_if_majority_unmapped(records, unmapped):
    """Fail with a helpful message when most records could not be mapped."""
    if unmapped > len(records) / 2:
        raw_keys = []
        if records and isinstance(records[0], dict):
            raw_keys = sorted(str(key) for key in records[0].keys())
        listed = ', '.join(raw_keys) if raw_keys else '(no keys)'
        raise FieldMappingError(
            f'{unmapped} of {len(records)} records had no mapped values or '
            f'were missing required fields. Raw keys in the first record: '
            f'{listed}. Update FIELD_MAP or REQUIRED.'
        )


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


def flatten_record(record, csv_transform=None):
    """Return a copy of a record with dict/list values serialized for CSV."""
    flattened = {}
    for key, value in record.items():
        if isinstance(value, (dict, list)):
            flattened[key] = json.dumps(value, ensure_ascii=False, sort_keys=True)
        else:
            flattened[key] = value
    if csv_transform is not None:
        flattened = csv_transform(flattened)
    return {
        key: _safe_csv_value(value)
        for key, value in flattened.items()
    }


CSV_FORMULA_PREFIXES = ('=', '+', '-', '@', '\t', '\r')
EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
PHONE_PATTERN = re.compile(r'(?<!\w)(?:\+?\d[\d\s().\-]{7,}\d)(?!\w)')


def _safe_csv_value(value):
    """Prefix spreadsheet formula triggers so CSV cells stay literal text."""
    if isinstance(value, str) and value.startswith(CSV_FORMULA_PREFIXES):
        return "'" + value
    return value


def scrub_contact_info(value):
    """Remove email addresses and phone numbers from social text."""
    if not isinstance(value, str):
        return value

    cleaned = EMAIL_PATTERN.sub('[email removed]', value)

    def replace_phone(match):
        digits = re.sub(r'\D', '', match.group(0))
        return '[phone removed]' if len(digits) >= 10 else match.group(0)

    return PHONE_PATTERN.sub(replace_phone, cleaned)


def write_outputs(
    rows,
    output_dir,
    skill,
    tool_ids,
    params,
    cost_estimate,
    input_count,
    extra_counts=None,
    history_path=None,
    partial=False,
    partial_message=None,
    csv_transform=None,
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
                writer.writerow(flatten_record(row, csv_transform))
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
        'partial': bool(partial),
        'partial_message': partial_message,
        'results_json': str(results_json),
        'results_csv': str(results_csv),
    }
    manifest_path = out_dir / 'manifest.json'
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )

    if history_path:
        history_file = Path(history_path)
    else:
        history_file = out_dir.parent.parent / 'history.jsonl'
    history_file.parent.mkdir(parents=True, exist_ok=True)
    with history_file.open('a', encoding='utf-8') as handle:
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
    parser.add_argument(
        'raw',
        nargs='+',
        help='Path(s) to raw JSON result(s), or - for stdin; several files need --merge',
    )
    parser.add_argument(
        'output_dir',
        help='Directory for results and manifest',
    )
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
    parser.add_argument(
        '--records-key',
        default=None,
        help='Key for the record list when the result contains more than one list',
    )
    parser.add_argument(
        '--history',
        default=None,
        help='Path for the run history JSONL file (default: output_dir/../..)',
    )
    if configure is not None:
        configure(parser)
    return parser


def run_cli(
    skill,
    description,
    processor,
    configure=None,
    argv=None,
    csv_transform=None,
):
    """Run a cleanup CLI; processor(records, args) returns (rows, extra_counts)."""
    parser = build_parser(skill, description, configure=configure)
    args = parser.parse_args(argv)

    try:
        params = parse_params(args.params)
        raw_paths = args.raw if isinstance(args.raw, list) else [args.raw]
        if len(raw_paths) > 1 and not getattr(args, 'merge', False):
            raise ValueError('Multiple raw files require --merge.')

        all_records = []
        for raw_path in raw_paths:
            data, _source = load_raw(raw_path)
            all_records.extend(extract_records(data, args.records_key))

        partial, partial_message = get_partial_status(all_records)
        records = [record for record in all_records if not is_meta_only(record)]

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
            history_path=args.history,
            partial=partial,
            partial_message=partial_message,
            csv_transform=csv_transform,
        )
    except FieldMappingError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 3
    except Exception as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2

    if partial:
        print(
            f'WARNING: partial results: {partial_message}',
            file=sys.stderr,
        )

    print(f"Wrote {manifest['counts']['output']} rows to {args.output_dir}")
    return 0
