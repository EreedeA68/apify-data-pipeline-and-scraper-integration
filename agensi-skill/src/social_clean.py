SKILL_NAME = 'social-discovery'
DESCRIPTION = 'Normalize social posts, score engagement and list the top posts.'

# =============================================================================
# INPUT FIELD MAPPING (TODO(verify) against real Agensi tool output)
# Change only these raw field names once the tool result shape is confirmed.
# =============================================================================
FIELD_MAP = {
    'platform': ('platform',),
    'query': ('query',),
    'account': ('account',),
    'post_url': ('post_url',),
    'engagement_score': ('engagement_score',),
    'record_id': ('record_id',),
}
# =============================================================================

# TODO(verify): add confirmed metric field names and weights once tool output is
# available. With an empty mapping, an existing engagement_score is preserved.
ENGAGEMENT_WEIGHTS = {}


def compute_engagement_score(row):
    existing = as_number(row.get('engagement_score'))
    if existing:
        return round(existing, 2)

    total = 0.0
    for field, weight in ENGAGEMENT_WEIGHTS.items():
        total += as_number(row.get(field)) * weight
    return round(total, 2)


def process_records(records, args):
    rows = []
    unmapped = 0
    for record in records:
        row = map_record(record, FIELD_MAP)
        if all(value is None for value in row.values()):
            unmapped += 1
            continue
        row['engagement_score'] = compute_engagement_score(row)
        rows.append(row)

    raise_if_majority_unmapped(records, unmapped)

    rows.sort(key=lambda row: row.get('engagement_score') or 0, reverse=True)
    top = rows[: max(0, args.top)]

    print(f'Top {len(top)} posts:')
    for row in top:
        account = row.get('account') or ''
        url = row.get('post_url') or ''
        print(f"  {row.get('engagement_score')}: {account} {url}".rstrip())

    return rows, {
        'top': len(top),
        'requested_top': args.top,
        'unmapped': unmapped,
    }


def configure(parser):
    parser.add_argument(
        '--top',
        type=int,
        default=10,
        help='Number of top posts to print (default: 10)',
    )


def main(argv=None):
    return run_cli(SKILL_NAME, DESCRIPTION, process_records, configure, argv)


if __name__ == '__main__':
    sys.exit(main())
