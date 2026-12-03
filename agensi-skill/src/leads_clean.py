SKILL_NAME = 'local-lead-finder'
DESCRIPTION = 'Normalize, deduplicate and filter local business leads.'
SOURCE = 'google_maps'

# Confirmed against apify.google.serp.maps. The first matching field wins.
FIELD_MAP = {
    'company_name': ('name', 'title'),
    'address': ('address',),
    'location': ('city',),
    'website': ('website',),
    'phone': ('phone',),
    'rating': ('rating', 'totalScore'),
    'review_count': ('reviewsCount', 'review_count'),
    'categories': ('categories',),
    'maps_url': ('google_maps_url', 'url'),
    'record_id': ('place_id', 'placeId'),
}

REQUIRED = ('company_name',)


def _has_website(row):
    return bool(str(row.get('website') or '').strip())


def _lead_key(row):
    name = text_key(row.get('company_name'))
    place = text_key(row.get('address')) or text_key(row.get('location'))
    return name, place


def csv_phone_transform(row):
    """Keep the CSV phone national and unescaped; JSON keeps the original."""
    phone = row.get('phone')
    if isinstance(phone, str) and phone.startswith('+'):
        row = dict(row)
        row['phone'] = phone[1:]
    return row


def process_records(records, args):
    rows = []
    seen = set()
    duplicates = 0
    filtered = 0
    unmapped = 0

    for record in records:
        if is_meta_only(record):
            continue

        row = map_record(record, FIELD_MAP)
        if missing_required(row, REQUIRED):
            unmapped += 1
            continue

        row['source'] = SOURCE
        row['website_present'] = _has_website(row)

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
        help='Fallback filter for raw results that were not filtered at the source',
    )


def main(argv=None):
    return run_cli(
        SKILL_NAME,
        DESCRIPTION,
        process_records,
        configure,
        argv,
        csv_transform=csv_phone_transform,
    )


if __name__ == '__main__':
    sys.exit(main())
