SKILL_NAME = 'hiring-intel'
DESCRIPTION = 'Normalize, deduplicate and summarize job postings.'

# =============================================================================
# INPUT FIELD MAPPING (TODO(verify) against real Agensi tool output)
# Change only these raw field names once the tool result shape is confirmed.
# =============================================================================
FIELD_MAP = {
    'job_title': ('job_title',),
    'company': ('company',),
    'location': ('location',),
    'posted_date': ('posted_date',),
    'source': ('source',),
    'record_id': ('record_id',),
}
# =============================================================================


def _job_key(row):
    return (
        text_key(row.get('job_title')),
        text_key(row.get('company')),
        text_key(row.get('location')),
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

    for record in records:
        row = map_record(record, FIELD_MAP)
        key = _job_key(row)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        rows.append(row)

    by_company = _count_by(rows, 'company')
    by_title = _count_by(rows, 'job_title')

    print('Counts by company:')
    for name, count in by_company.items():
        print(f'  {name}: {count}')
    print('Counts by title:')
    for title, count in by_title.items():
        print(f'  {title}: {count}')

    return rows, {
        'duplicates_removed': duplicates,
        'by_company': by_company,
        'by_title': by_title,
    }


def main(argv=None):
    return run_cli(SKILL_NAME, DESCRIPTION, process_records, None, argv)


if __name__ == '__main__':
    sys.exit(main())
