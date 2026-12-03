import csv
import importlib.util
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest


AGENSI_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / 'fixtures'

SCRIPTS = {
    'leads': ('local-lead-finder', 'leads_clean.py'),
    'hiring': ('hiring-intel', 'jobs_clean.py'),
    'social': ('social-discovery', 'social_clean.py'),
}

EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
PHONE_PATTERN = re.compile(
    r'(?<!\w)(?:\+\d{1,3}[\s.-]?)?'
    r'(?:\(\d{3}\)[\s.-]?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\w)'
)


@pytest.fixture(scope='session')
def built_pack():
    result = subprocess.run(
        [sys.executable, str(AGENSI_ROOT / 'build.py')],
        cwd=AGENSI_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'ZIP verified' in result.stdout
    return AGENSI_ROOT / 'pack'


@pytest.fixture(scope='session')
def build_module():
    spec = importlib.util.spec_from_file_location(
        'agensi_build', AGENSI_ROOT / 'build.py'
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cleanup(pack_dir, skill, raw_paths, output_dir, cwd, extra=()):
    folder, script = SCRIPTS[skill]
    script_path = pack_dir / folder / 'scripts' / script
    if not isinstance(raw_paths, (list, tuple)):
        raw_paths = [raw_paths]
    return subprocess.run(
        [
            sys.executable,
            str(script_path),
            *extra,
            *[str(path) for path in raw_paths],
            str(output_dir),
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def load_results(output_dir):
    return json.loads((Path(output_dir) / 'results.json').read_text(encoding='utf-8'))


def load_manifest(output_dir):
    return json.loads((Path(output_dir) / 'manifest.json').read_text(encoding='utf-8'))


def load_csv(output_dir):
    with (Path(output_dir) / 'results.csv').open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def make_output_dir(tmp_path, skill):
    return tmp_path / 'agensi-results' / skill / '20260101T000000Z'


def write_json(path, data):
    path.write_text(json.dumps(data), encoding='utf-8')
    return path


def test_leads_real_fixture_outputs_and_partial(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(
        built_pack, 'leads', FIXTURES / 'real_maps_leads.json', out, tmp_path
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 2

    first = rows[0]
    assert first['company_name'] == 'West Lake Hills Dental'
    assert first['address'] == (
        '4105 Westbank Dr Ste 103, Austin, TX 78746, United States'
    )
    assert first['location'] == 'Austin'
    assert first['website'] is None
    assert first['phone'] == '+1 512-555-0101'
    assert first['rating'] == 5
    assert first['review_count'] is None
    assert first['categories'] == ['Dentist', 'Dental clinic']
    assert first['maps_url'].startswith('https://www.google.com/maps/place/')
    assert first['record_id'] == 'ChIJ7enkRZJKW4YR3Q2zco3yzKk'
    assert first['source'] == 'google_maps'
    assert first['website_present'] is False

    second = rows[1]
    assert second['company_name'] == 'Menchaca Family Dentistry'
    assert second['rating'] == 4.6
    assert second['categories'] == [
        'Cosmetic dentist',
        'Dental implants provider',
        'Denture care center',
    ]

    manifest = load_manifest(out)
    assert manifest['partial'] is True
    assert manifest['partial_message'] == 'run timeout reached: 2 rows done'
    assert manifest['counts'] == {
        'input': 2,
        'output': 2,
        'duplicates_removed': 0,
        'filtered_out': 0,
        'unmapped': 0,
    }
    assert 'WARNING: partial results:' in result.stderr
    assert 'run timeout reached: 2 rows done' in result.stderr

    csv_rows = load_csv(out)
    assert csv_rows[0]['company_name'] == 'West Lake Hills Dental'
    assert json.loads(csv_rows[0]['categories']) == ['Dentist', 'Dental clinic']

    history = (tmp_path / 'agensi-results' / 'history.jsonl').read_text(
        encoding='utf-8'
    )
    assert len([line for line in history.splitlines() if line.strip()]) == 1


def test_leads_csv_phone_drops_leading_plus(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(
        built_pack, 'leads', FIXTURES / 'real_maps_leads.json', out, tmp_path
    )
    assert result.returncode == 0, result.stdout + result.stderr

    csv_rows = load_csv(out)
    assert csv_rows[0]['phone'] == '1 512-555-0101'
    assert not csv_rows[0]['phone'].startswith("'")

    rows = load_results(out)
    assert rows[0]['phone'] == '+1 512-555-0101'


def test_meta_only_stopped_row_is_skipped_but_marks_partial(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [
            {
                '_meta': {
                    'status': 'stopped',
                    'message': 'no rows before timeout',
                }
            }
        ],
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert load_results(out) == []
    manifest = load_manifest(out)
    assert manifest['partial'] is True
    assert manifest['partial_message'] == 'no rows before timeout'
    assert manifest['counts']['input'] == 0
    assert manifest['counts']['unmapped'] == 0
    assert 'WARNING: partial results:' in result.stderr


def test_leads_deduplicates_by_name_and_address(built_pack, tmp_path):
    duplicate = {
        'name': 'Northfield Home Services',
        'address': '1 Main St',
        'city': 'Austin',
    }
    raw = write_json(
        tmp_path / 'raw.json',
        [
            duplicate,
            dict(duplicate),
            {
                'name': 'Summit Interior Studio',
                'address': '2 Main St',
                'city': 'Denver',
            },
        ],
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert [row['company_name'] for row in load_results(out)] == [
        'Northfield Home Services',
        'Summit Interior Studio',
    ]
    assert load_manifest(out)['counts']['duplicates_removed'] == 1


def test_leads_no_website_fallback_filter(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [
            {
                'name': 'Has Site',
                'city': 'Austin',
                'website': 'https://example.com',
            },
            {'name': 'No Site', 'city': 'Austin', 'website': None},
        ],
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(
        built_pack, 'leads', raw, out, tmp_path, ('--no-website',)
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert [row['company_name'] for row in load_results(out)] == ['No Site']
    assert load_manifest(out)['counts']['filtered_out'] == 1


def test_leads_missing_required_field_counts_as_unmapped(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [{'name': 'A', 'city': 'Austin'}, {'city': 'Denver'}],
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert len(load_results(out)) == 1
    manifest = load_manifest(out)
    assert manifest['counts']['output'] == 1
    assert manifest['counts']['unmapped'] == 1


def test_leads_majority_unmapped_records_fail_loudly(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        {'places': [{'street': '1'}, {'street': '2'}]},
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 3
    assert 'street' in result.stderr
    assert 'no mapped values' in result.stderr
    assert 'missing required fields' in result.stderr
    assert not (out / 'results.json').exists()


def test_hiring_real_linkedin_fixture(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(
        built_pack, 'hiring', FIXTURES / 'real_linkedin_jobs.json', out, tmp_path
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 5

    first = rows[0]
    assert first['job_title'] == 'Research Scientist'
    assert first['company'] == 'The University of Texas at Austin'
    assert first['location'] == 'Austin, TX'
    assert first['posted_date'] == '2026-04-16T19:45:26.000Z'
    assert first['url'] == 'https://www.linkedin.com/jobs/view/4393927869/'
    assert first['salary'] is None
    assert first['workplace'] is None
    assert first['record_id'] == '4393927869'
    assert first['source'] == 'linkedin'

    second = rows[1]
    assert second['salary'] == '85,000 - 105,000 USD'
    assert second['workplace'] == 'remote'

    manifest = load_manifest(out)
    assert manifest['partial'] is False
    assert manifest['counts']['input'] == 5
    assert manifest['counts']['output'] == 5
    assert manifest['counts']['unmapped'] == 0
    assert manifest['counts']['by_company']['The University of Texas at Austin'] == 1
    assert 'Counts by company:' in result.stdout
    assert 'The University of Texas at Austin: 1' in result.stdout


def test_hiring_real_indeed_fixture_reads_results_envelope(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(
        built_pack, 'hiring', FIXTURES / 'real_indeed_jobs.json', out, tmp_path
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 5

    first = rows[0]
    assert first['job_title'] == 'Data Analyst'
    assert first['company'] == 'Sedgwick'
    assert first['location'] == 'Austin, TX 78711'
    assert first['posted_date'] == '2026-12-02T19:05:29.432Z'
    assert first['url'] == 'https://www.indeed.com/viewjob?jk=e3def8bee6550600'
    assert first['salary'] is None
    assert first['record_id'] == 'e3def8bee6550600'
    assert first['source'] == 'indeed'

    assert rows[2]['job_title'] == 'Business Analyst – Entry Level'
    assert rows[2]['salary'] == '$46,400 - $85,100 a year'

    manifest = load_manifest(out)
    assert manifest['partial'] is False
    assert manifest['counts']['input'] == 5
    assert manifest['counts']['output'] == 5
    assert manifest['counts']['unmapped'] == 0


def test_hiring_merge_real_sources(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(
        built_pack,
        'hiring',
        [FIXTURES / 'real_linkedin_jobs.json', FIXTURES / 'real_indeed_jobs.json'],
        out,
        tmp_path,
        ('--merge',),
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 10
    assert {row['source'] for row in rows} == {'linkedin', 'indeed'}

    manifest = load_manifest(out)
    assert manifest['counts']['input'] == 10
    assert manifest['counts']['output'] == 10
    assert manifest['counts']['duplicates_removed'] == 0
    assert manifest['counts']['by_source'] == {'linkedin': 5, 'indeed': 5}


@pytest.mark.parametrize(
    'indeed_location', ['Austin, TX 78711', 'Austin, TX 78711-1234']
)
def test_hiring_merge_dedupes_normalized_locations(
    built_pack, tmp_path, indeed_location
):
    linkedin = write_json(
        tmp_path / 'linkedin.json',
        [
            {
                'id': 'li-1',
                'title': 'Data Analyst',
                'linkedinUrl': 'https://www.linkedin.com/jobs/view/li-1/',
                'company': {'name': 'Acme'},
                'location': {'linkedinText': 'Austin, TX'},
                'postedDate': '2026-12-01',
                'salary': {'text': None},
                'workplaceType': 'remote',
            }
        ],
    )
    indeed = write_json(
        tmp_path / 'indeed.json',
        [
            {
                'id': 'in-1',
                'title': 'Data Analyst',
                'url': 'https://www.indeed.com/viewjob?jk=in-1',
                'company': 'Acme',
                'location': indeed_location,
                'posted_at': '2026-12-02',
                'platform': 'indeed',
            }
        ],
    )

    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(
        built_pack, 'hiring', [linkedin, indeed], out, tmp_path, ('--merge',)
    )

    assert result.returncode == 0, result.stdout + result.stderr
    rows = load_results(out)
    assert len(rows) == 1
    assert rows[0]['source'] == 'linkedin'
    assert rows[0]['location'] == 'Austin, TX'
    assert load_manifest(out)['counts']['duplicates_removed'] == 1


def test_hiring_source_override(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [
            {
                'id': 'x',
                'title': 'Data Analyst',
                'company': 'Acme',
                'location': 'Austin, TX',
                'url': 'https://www.indeed.com/viewjob?jk=x',
                'posted_at': '2026-12-02',
            }
        ],
    )

    out = make_output_dir(tmp_path, 'hiring-intel')
    auto = run_cleanup(built_pack, 'hiring', raw, out, tmp_path)
    assert auto.returncode == 3
    assert 'missing required fields' in auto.stderr

    forced = run_cleanup(
        built_pack, 'hiring', raw, out, tmp_path, ('--source', 'indeed')
    )
    assert forced.returncode == 0, forced.stdout + forced.stderr
    rows = load_results(out)
    assert len(rows) == 1
    assert rows[0]['source'] == 'indeed'
    assert rows[0]['job_title'] == 'Data Analyst'


def test_social_real_tiktok_fixture(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'social-discovery')
    result = run_cleanup(
        built_pack,
        'social',
        FIXTURES / 'real_tiktok_posts.json',
        out,
        tmp_path,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 5
    assert [row['engagement_score'] for row in rows] == [
        271773.0,
        57279.0,
        36281.0,
        20160.0,
        15535.0,
    ]

    first_post = next(
        row for row in rows if row['record_id'] == '7706182526619897118'
    )
    assert first_post['account'] == 'creator_a'
    assert first_post['post_url'] == (
        'https://www.tiktok.com/@creator_a/video/7706182526619897118'
    )
    assert 'CommonWealth Coffeehouse' in first_post['caption']
    assert first_post['likes'] == 7616
    assert first_post['comments'] == 28
    assert first_post['shares'] == 2621
    assert first_post['views'] == 95724
    assert first_post['posted_at'] == '2026-11-09T14:44:17.000Z'
    assert first_post['platform'] == 'tiktok'
    assert first_post['engagement_score'] == 15535.0

    manifest = load_manifest(out)
    assert manifest['partial'] is False
    assert manifest['counts']['input'] == 5
    assert manifest['counts']['output'] == 5
    assert manifest['counts']['unmapped'] == 0


def test_social_real_instagram_fixture(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'social-discovery')
    result = run_cleanup(
        built_pack,
        'social',
        FIXTURES / 'real_instagram_posts.json',
        out,
        tmp_path,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 5
    assert [row['engagement_score'] for row in rows] == [
        22193.0,
        4243.0,
        1942.0,
        743.0,
        453.0,
    ]

    first_post = next(
        row for row in rows if row['record_id'] == '4043468419213809193'
    )
    assert first_post['account'] == 'graceandgathercoffeee'
    assert first_post['post_url'] == 'https://www.instagram.com/p/DgdSRqjv9Yp/'
    assert 'redacted@example.com' not in first_post['caption']
    assert '[email removed]' in first_post['caption']
    assert first_post['likes'] == 431
    assert first_post['comments'] == 11
    assert first_post['shares'] is None
    assert first_post['views'] is None
    assert first_post['posted_at'] == '2026-12-02T19:20:31.000Z'
    assert first_post['platform'] == 'instagram'
    assert first_post['engagement_score'] == 453.0

    clip = next(row for row in rows if row['record_id'] == '4041973533625850014')
    assert clip['shares'] == 31
    assert clip['views'] == 531309
    assert clip['engagement_score'] == 4243.0


def test_social_platform_override(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [
            {
                'id': 'x',
                'url': 'https://www.instagram.com/p/x/',
                'caption': 'hello',
                'likesCount': 1,
                'commentsCount': 2,
                'timestamp': '2026-12-01',
            }
        ],
    )

    out = make_output_dir(tmp_path, 'social-discovery')
    auto = run_cleanup(built_pack, 'social', raw, out, tmp_path)
    assert auto.returncode == 3
    assert 'missing required fields' in auto.stderr

    forced = run_cleanup(
        built_pack, 'social', raw, out, tmp_path, ('--platform', 'instagram')
    )
    assert forced.returncode == 0, forced.stdout + forced.stderr
    rows = load_results(out)
    assert len(rows) == 1
    assert rows[0]['platform'] == 'instagram'
    assert rows[0]['post_url'] == 'https://www.instagram.com/p/x/'
    assert rows[0]['engagement_score'] == 5.0


def test_social_privacy_drops_emails_and_phones(built_pack, tmp_path):
    outputs = {}
    for platform, fixture in (
        ('tiktok', 'real_tiktok_posts.json'),
        ('instagram', 'real_instagram_posts.json'),
    ):
        out = tmp_path / f'agensi-results/social-discovery/{platform}'
        result = run_cleanup(
            built_pack, 'social', FIXTURES / fixture, out, tmp_path
        )
        assert result.returncode == 0, result.stdout + result.stderr
        outputs[platform] = out

    for out in outputs.values():
        text = (out / 'results.json').read_text(encoding='utf-8')
        text += (out / 'results.csv').read_text(encoding='utf-8')

        assert 'redacted@example.com' not in text
        assert not EMAIL_PATTERN.search(text)
        assert not PHONE_PATTERN.search(text)
        assert '"emails"' not in text
        assert '"phones"' not in text
        assert '"channel"' not in text


def test_csv_flattens_nested_values(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        [
            {
                'id': 'li-1',
                'title': 'Data Analyst',
                'linkedinUrl': 'https://www.linkedin.com/jobs/view/li-1/',
                'company': {'name': 'Acme'},
                'location': {'linkedinText': 'Austin, TX'},
            }
        ],
    )

    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(built_pack, 'hiring', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr

    csv_rows = load_csv(out)
    assert csv_rows[0]['location'] == 'Austin, TX'


@pytest.mark.parametrize('skill', ['leads', 'hiring', 'social'])
def test_empty_results_are_handled(built_pack, tmp_path, skill):
    raw = write_json(tmp_path / 'empty.json', [])

    out = make_output_dir(tmp_path, skill)
    result = run_cleanup(built_pack, skill, raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert load_results(out) == []
    assert load_manifest(out)['counts']['input'] == 0
    assert load_manifest(out)['counts']['output'] == 0


@pytest.mark.parametrize('skill', ['leads', 'hiring', 'social'])
def test_malformed_input_fails_cleanly(built_pack, tmp_path, skill):
    raw = tmp_path / 'broken.json'
    raw.write_text('{"not": ', encoding='utf-8')

    out = make_output_dir(tmp_path, skill)
    result = run_cleanup(built_pack, skill, raw, out, tmp_path)
    assert result.returncode != 0
    assert 'Malformed JSON input' in result.stderr


def test_history_path_can_be_overridden(built_pack, tmp_path):
    raw = write_json(tmp_path / 'raw.json', [{'name': 'A', 'city': 'Austin'}])
    out = make_output_dir(tmp_path, 'local-lead-finder')
    history = tmp_path / 'custom-history' / 'history.jsonl'

    result = run_cleanup(
        built_pack, 'leads', raw, out, tmp_path, ('--history', str(history))
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert history.exists()
    assert not (tmp_path / 'agensi-results' / 'history.jsonl').exists()


@pytest.mark.parametrize(
    'value',
    ['=SUM(A1:A2)', '+SUM(A1:A2)', '-SUM(A1:A2)', '@home', '\tvalue', '\rvalue'],
)
def test_csv_formula_prefixes_are_escaped_only_in_csv(built_pack, tmp_path, value):
    raw = write_json(
        tmp_path / 'raw.json',
        [{'name': value, 'city': 'Austin', 'address': '1 Main St'}],
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr

    csv_rows = load_csv(out)
    assert csv_rows[0]['company_name'] == "'" + value

    rows = load_results(out)
    assert rows[0]['company_name'] == value
    assert rows[0]['location'] == 'Austin'


def test_records_key_selects_the_right_list(built_pack, tmp_path):
    raw = write_json(
        tmp_path / 'raw.json',
        {
            'places': [{'name': 'A', 'city': 'X'}],
            'meta': [{'count': 1}],
        },
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    auto = run_cleanup(built_pack, 'leads', raw, out, tmp_path)
    assert auto.returncode == 2
    assert '--records-key' in auto.stderr

    selected = run_cleanup(
        built_pack,
        'leads',
        raw,
        out,
        tmp_path,
        ('--records-key', 'places'),
    )
    assert selected.returncode == 0, selected.stdout + selected.stderr
    assert [row['company_name'] for row in load_results(out)] == ['A']


def test_build_outside_link_check_covers_shared_and_scripts(
    tmp_path, build_module
):
    pack = tmp_path / 'pack'
    shared = pack / 'shared'
    scripts = pack / 'demo' / 'scripts'
    shared.mkdir(parents=True)
    scripts.mkdir(parents=True)
    (shared / 'bad.md').write_text('see https://example.com', encoding='utf-8')
    (scripts / 'bad.py').write_text('# www.example.com', encoding='utf-8')

    errors = build_module.check_no_outside_links(pack)

    assert any('bad.md' in error for error in errors)
    assert any('bad.py' in error for error in errors)


@pytest.mark.parametrize(
    'folder,script,tool_ids',
    [
        ('local-lead-finder', 'leads_clean.py', {'apify.google.serp.maps'}),
        (
            'hiring-intel',
            'jobs_clean.py',
            {'apify.linkedin.search.jobs', 'everyinfra:indeed.search'},
        ),
        (
            'social-discovery',
            'social_clean.py',
            {
                'apify:apidojo.tiktok-scraper',
                'apify:apify.instagram-hashtag-scraper',
            },
        ),
    ],
)
def test_skill_tools_and_bundled_script_wording(
    folder, script, tool_ids, build_module
):
    text = (AGENSI_ROOT / 'pack' / folder / 'SKILL.md').read_text(encoding='utf-8')

    assert build_module.extract_tool_ids(text) == tool_ids
    assert 'TODO(verify)' not in text
    assert f'Run the bundled script `{script}`' in text
    assert 'python scripts/' not in text


def test_build_checks_the_built_zip(built_pack):
    zips = sorted((AGENSI_ROOT / 'dist').glob('apify-data-pipeline-pack-*.zip'))
    assert zips, 'build.py did not produce a pack ZIP'

    with zipfile.ZipFile(zips[-1]) as archive:
        names = set(archive.namelist())

    assert 'local-lead-finder/SKILL.md' in names
    assert 'hiring-intel/SKILL.md' in names
    assert 'social-discovery/SKILL.md' in names
    assert 'local-lead-finder/scripts/leads_clean.py' in names
    assert 'shared/cost-and-safety.md' in names

    result = subprocess.run(
        [sys.executable, str(AGENSI_ROOT / 'build.py')],
        cwd=AGENSI_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'All checks passed.' in result.stdout
    assert 'ZIP verified' in result.stdout
