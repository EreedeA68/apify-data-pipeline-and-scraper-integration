SKILL_NAME = 'hiring-intel'
DESCRIPTION = 'Normalize, deduplicate and summarize job postings.'

# Confirmed against apify.linkedin.search.jobs. The first matching field wins.
LINKEDIN_FIELD_MAP = {
    'job_title': ('title',),
    'company': ('company.name',),
    'location': ('location.linkedinText',),
    'posted_date': ('postedDate',),
    'url': ('linkedinUrl',),
    'salary': ('salary.text',),
    'workplace': ('workplaceType',),
    'record_id': ('id',),
}

# Confirmed against everyinfra:indeed.search. The first matching field wins.
INDEED_FIELD_MAP = {
    'job_title': ('title',),
    'company': ('company',),
    'location': ('location',),
    'posted_date': ('posted_at',),
    'url': ('url',),
    'salary': ('salary',),
    'record_id': ('id',),
}

FIELD_MAPS = {
    'linkedin': LINKEDIN_FIELD_MAP,
    'indeed': INDEED_FIELD_MAP,
}

REQUIRED = ('job_title', 'company')


def detect_source(record):
    """Detect the job source from the confirmed raw result shapes."""
    if not isinstance(record, dict):
        return None
    if 'linkedinUrl' in record:
        return 'linkedin'
    if record.get('platform') == 'indeed':
        return 'indeed'
    return None


def _normalize_location(value):
    """Drop a trailing ZIP code so 'Austin, TX 78711' matches 'Austin, TX'."""
    text = str(value or '').strip()
    text = re.sub(r'\s+\d{5}(?:-\d{4})?\s*$', '', text).rstrip(' ,')
    return text_key(text)


def _job_key(row):
    return (
        text_key(row.get('job_title')),
        text_key(row.get('company')),
        _normalize_location(row.get('location')),
    )


def _count_by(rows, field):
    counts = {}
    for row in rows:
        key = str(row.get(field) or 'unknown').strip() or 'unknown'
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def process_records(records, args):
    rows = []
    seen = set()
    duplicates = 0
    unmapped = 0
    forced_source = getattr(args, 'source', None)

    for record in records:
        if is_meta_only(record):
            continue

        source = forced_source or detect_source(record)
        if source is None:
            unmapped += 1
            continue

        row = map_record(record, FIELD_MAPS[source])
        if missing_required(row, REQUIRED):
            unmapped += 1
            continue

        row['source'] = source
        key = _job_key(row)
        key_is_empty = key == ('', '', '')
        if not key_is_empty and key in seen:
            duplicates += 1
            continue
        if not key_is_empty:
            seen.add(key)
        rows.append(row)

    raise_if_majority_unmapped(records, unmapped)

    by_company = _count_by(rows, 'company')
    by_title = _count_by(rows, 'job_title')
    by_source = _count_by(rows, 'source')

    print('Counts by company:')
    for name, count in by_company.items():
        print(f'  {name}: {count}')
    print('Counts by title:')
    for title, count in by_title.items():
        print(f'  {title}: {count}')

    return rows, {
        'duplicates_removed': duplicates,
        'unmapped': unmapped,
        'by_company': by_company,
        'by_title': by_title,
        'by_source': by_source,
    }


def configure(parser):
    parser.add_argument(
        '--source',
        choices=('linkedin', 'indeed'),
        default=None,
        help='Force the job source instead of detecting it per record',
    )
    parser.add_argument(
        '--merge',
        action='store_true',
        help='Merge several raw files and deduplicate across sources',
    )


def main(argv=None):
    return run_cli(SKILL_NAME, DESCRIPTION, process_records, configure, argv)


if __name__ == '__main__':
    sys.exit(main())
