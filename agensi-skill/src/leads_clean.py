SKILL_NAME = 'local-lead-finder'
DESCRIPTION = 'Normalize, deduplicate and filter local business leads.'

# =============================================================================
# INPUT FIELD MAPPING (TODO(verify) against real Agensi tool output)
# Change only these raw field names once the tool result shape is confirmed.
# =============================================================================
FIELD_MAP = {
    'company_name': ('company_name',),
    'address': ('address',),
    'location': ('location',),
    'source': ('source',),
    'website': ('website',),
    'website_present': ('website_present',),
    'contact_signal': ('contact_signal',),
    'record_id': ('record_id',),
}
# =============================================================================


def _is_true(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {'1', 'true', 'yes', 'y'}
    return False


def _has_website(row):
    if row.get('website_present') is not None:
        return _is_true(row.get('website_present'))
    return bool(str(row.get('website') or '').strip())


def _lead_key(row):
    name = text_key(row.get('company_name'))
    place = text_key(row.get('address')) or text_key(row.get('location'))
    return name, place


def process_records(records, args):
    rows = []
    seen = set()
    duplicates = 0
    filtered = 0
    unmapped = 0

    for record in records:
        row = map_record(record, FIELD_MAP)
        if all(value is None for value in row.values()):
            unmapped += 1
            continue

        row['website_present'] = _has_website(row)
        if not row.get('contact_signal'):
            row['contact_signal'] = 'unknown'

        key = _lead_key(row)
        key_is_empty = key == ('', '')
        if not key_is_empty and key in seen:
            duplicates += 1
            continue
        if not key_is_empty:
            seen.add(key)

        if getattr(args, 'no_website', False) and row['website_present']:
            filtered += 1
            continue

        rows.append(row)

    raise_if_majority_unmapped(records, unmapped)
    return rows, {
        'duplicates_removed': duplicates,
        'filtered_out': filtered,
        'unmapped': unmapped,
    }


def configure(parser):
    parser.add_argument(
        '--no-website',
        action='store_true',
        help='Keep only leads that do not have a website',
    )


def main(argv=None):
    return run_cli(SKILL_NAME, DESCRIPTION, process_records, configure, argv)


if __name__ == '__main__':
    sys.exit(main())
