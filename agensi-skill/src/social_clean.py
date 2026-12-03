SKILL_NAME = 'social-discovery'
DESCRIPTION = 'Normalize social posts, score engagement and list the top posts.'

# Confirmed against apify:apidojo.tiktok-scraper. First matching field wins.
TIKTOK_FIELD_MAP = {
    'account': ('channel.username',),
    'post_url': ('postPage',),
    'caption': ('title',),
    'likes': ('likes',),
    'comments': ('comments',),
    'shares': ('shares',),
    'views': ('views',),
    'posted_at': ('uploadedAtFormatted',),
    'record_id': ('id',),
}

# Confirmed against apify:apify.instagram-hashtag-scraper. First match wins.
INSTAGRAM_FIELD_MAP = {
    'account': ('ownerUsername',),
    'post_url': ('url',),
    'caption': ('caption',),
    'likes': ('likesCount',),
    'comments': ('commentsCount',),
    'shares': ('sharesCount',),
    'views': ('videoPlayCount', 'igPlayCount'),
    'posted_at': ('timestamp',),
    'record_id': ('id',),
}

FIELD_MAPS = {
    'tiktok': TIKTOK_FIELD_MAP,
    'instagram': INSTAGRAM_FIELD_MAP,
}

REQUIRED = ('post_url',)
PRIVATE_CONTACT_KEYS = ('emails', 'phones')


def detect_platform(record):
    """Detect the social platform from the confirmed raw result shapes."""
    if not isinstance(record, dict):
        return None
    if 'postPage' in record or 'channel' in record:
        return 'tiktok'
    if (
        'ownerUsername' in record
        or 'shortCode' in record
        or 'productType' in record
    ):
        return 'instagram'
    return None


def compute_engagement_score(row):
    """Score = likes + 2 * comments + 3 * shares; missing metrics count as 0."""
    likes = as_number(row.get('likes'))
    comments = as_number(row.get('comments'))
    shares = as_number(row.get('shares'))
    return round(likes + 2 * comments + 3 * shares, 2)


def _drop_private_contact_fields(row):
    """Defensively remove email and phone collections from mapped rows."""
    for key in PRIVATE_CONTACT_KEYS:
        row.pop(key, None)

    channel = row.get('channel')
    if isinstance(channel, dict):
        row['channel'] = {
            key: value
            for key, value in channel.items()
            if key not in PRIVATE_CONTACT_KEYS
        }
    return row


def _scrub_caption(row):
    """Remove personal emails and phone numbers from public post text."""
    caption = row.get('caption')
    if isinstance(caption, str):
        row['caption'] = scrub_contact_info(caption)
    return row


def process_records(records, args):
    rows = []
    unmapped = 0
    forced_platform = getattr(args, 'platform', None)

    for record in records:
        if is_meta_only(record):
            continue

        platform = forced_platform or detect_platform(record)
        if platform is None:
            unmapped += 1
            continue

        row = map_record(record, FIELD_MAPS[platform])
        if missing_required(row, REQUIRED):
            unmapped += 1
            continue

        row['platform'] = platform
        _drop_private_contact_fields(row)
        _scrub_caption(row)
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
        '--platform',
        choices=('tiktok', 'instagram'),
        default=None,
        help='Force the platform instead of detecting it per record',
    )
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
