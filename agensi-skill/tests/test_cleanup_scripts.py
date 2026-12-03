import csv
import importlib.util
import json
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


def run_cleanup(pack_dir, skill, raw_path, output_dir, cwd, extra=()):
    folder, script = SCRIPTS[skill]
    script_path = pack_dir / folder / 'scripts' / script
    return subprocess.run(
        [sys.executable, str(script_path), str(raw_path), str(output_dir), *extra],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def load_results(output_dir):
    return json.loads((Path(output_dir) / 'results.json').read_text(encoding='utf-8'))


def load_manifest(output_dir):
    return json.loads((Path(output_dir) / 'manifest.json').read_text(encoding='utf-8'))


def make_output_dir(tmp_path, skill):
    return tmp_path / 'agensi-results' / skill / '20260101T000000Z'


def test_leads_fixture_outputs(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(
        built_pack, 'leads', FIXTURES / 'synthetic_leads.json', out, tmp_path
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 2
    assert rows[0]['company_name'] == 'Northfield Home Services'
    assert rows[0]['website_present'] is False
    assert rows[0]['contact_signal'] == 'social_profile_found'

    with (out / 'results.csv').open(newline='', encoding='utf-8') as handle:
        csv_rows = list(csv.DictReader(handle))
    assert csv_rows[0]['company_name'] == 'Northfield Home Services'

    manifest = load_manifest(out)
    assert manifest['counts'] == {
        'input': 2,
        'output': 2,
        'duplicates_removed': 0,
        'filtered_out': 0,
        'unmapped': 0,
    }
    assert {'tool_ids', 'params', 'timestamp', 'cost_estimate'} <= set(manifest)

    history = (tmp_path / 'agensi-results' / 'history.jsonl').read_text(
        encoding='utf-8'
    )
    assert len([line for line in history.splitlines() if line.strip()]) == 1


def test_leads_removes_duplicates_by_name_and_address(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    duplicate = {
        'company_name': 'Northfield Home Services',
        'location': 'Austin, TX',
        'website_present': False,
    }
    raw.write_text(
        json.dumps(
            [
                duplicate,
                dict(duplicate),
                {
                    'company_name': 'Summit Interior Studio',
                    'location': 'Denver, CO',
                    'website_present': False,
                },
            ]
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(load_results(out)) == 2
    assert load_manifest(out)['counts']['duplicates_removed'] == 1


def test_leads_no_website_filter(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps(
            [
                {'company_name': 'Has Site', 'location': 'Austin, TX', 'website_present': True},
                {'company_name': 'No Site', 'location': 'Austin, TX', 'website_present': False},
            ]
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path, ('--no-website',))
    assert result.returncode == 0, result.stdout + result.stderr
    rows = load_results(out)
    assert [row['company_name'] for row in rows] == ['No Site']
    assert load_manifest(out)['counts']['filtered_out'] == 1


def test_hiring_removes_duplicates_and_prints_counts(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    job = {
        'job_title': 'Data Analyst',
        'company': 'Acme Retail',
        'location': 'San Francisco, CA',
    }
    raw.write_text(
        json.dumps(
            [
                job,
                dict(job),
                {
                    'job_title': 'Machine Learning Engineer',
                    'company': 'Blue Orbit AI',
                    'location': 'Remote',
                },
            ]
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(built_pack, 'hiring', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert len(rows) == 2
    manifest = load_manifest(out)
    assert manifest['counts']['duplicates_removed'] == 1
    assert manifest['counts']['by_company']['Acme Retail'] == 1
    assert 'Counts by company:' in result.stdout
    assert 'Acme Retail: 1' in result.stdout


def test_social_sorts_and_lists_top_posts(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'social-discovery')
    result = run_cleanup(
        built_pack,
        'social',
        FIXTURES / 'synthetic_social.json',
        out,
        tmp_path,
        ('--top', '1'),
    )
    assert result.returncode == 0, result.stdout + result.stderr

    rows = load_results(out)
    assert [row['engagement_score'] for row in rows] == [82.0, 76.0]
    assert 'Top 1 posts:' in result.stdout
    assert '@urbanthreadsco' in result.stdout
    assert '@fitkitchenlab' not in result.stdout
    assert load_manifest(out)['counts']['requested_top'] == 1


def test_csv_flattens_nested_values(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps(
            [
                {
                    'job_title': 'Data Analyst',
                    'company': 'Acme Retail',
                    'location': {'city': 'Austin', 'country': 'US'},
                }
            ]
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'hiring-intel')
    result = run_cleanup(built_pack, 'hiring', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr

    with (out / 'results.csv').open(newline='', encoding='utf-8') as handle:
        rows = list(csv.DictReader(handle))
    assert json.loads(rows[0]['location']) == {'city': 'Austin', 'country': 'US'}


@pytest.mark.parametrize('skill', ['leads', 'hiring', 'social'])
def test_empty_results_are_handled(built_pack, tmp_path, skill):
    raw = tmp_path / 'empty.json'
    raw.write_text('[]', encoding='utf-8')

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


def test_majority_unmapped_records_fail_loudly(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps(
            {
                'places': [
                    {'title': 'A', 'street': '1'},
                    {'title': 'B', 'street': '2'},
                ]
            }
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 3
    assert 'title' in result.stderr
    assert 'street' in result.stderr
    assert 'no mapped values' in result.stderr
    assert not (out / 'results.json').exists()


def test_empty_duplicate_keys_are_not_duplicated(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps([{'record_id': 'lead_1'}, {'record_id': 'lead_2'}]),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert len(load_results(out)) == 2
    manifest = load_manifest(out)
    assert manifest['counts']['duplicates_removed'] == 0
    assert manifest['counts']['unmapped'] == 0


def test_history_path_can_be_overridden(built_pack, tmp_path):
    out = make_output_dir(tmp_path, 'local-lead-finder')
    history = tmp_path / 'custom-history' / 'history.jsonl'

    result = run_cleanup(
        built_pack,
        'leads',
        FIXTURES / 'synthetic_leads.json',
        out,
        tmp_path,
        ('--history', str(history)),
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert history.exists()
    assert not (tmp_path / 'agensi-results' / 'history.jsonl').exists()


@pytest.mark.parametrize(
    'value',
    ['=SUM(A1:A2)', '+SUM(A1:A2)', '-SUM(A1:A2)', '@home', '\tvalue', '\rvalue'],
)
def test_csv_formula_prefixes_are_escaped_only_in_csv(built_pack, tmp_path, value):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps(
            [
                {
                    'company_name': value,
                    'location': 'Austin, TX',
                    'record_id': 'lead_1',
                }
            ]
        ),
        encoding='utf-8',
    )

    out = make_output_dir(tmp_path, 'local-lead-finder')
    result = run_cleanup(built_pack, 'leads', raw, out, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr

    with (out / 'results.csv').open(newline='', encoding='utf-8') as handle:
        csv_rows = list(csv.DictReader(handle))
    assert csv_rows[0]['company_name'] == "'" + value

    rows = load_results(out)
    assert rows[0]['company_name'] == value
    assert rows[0]['location'] == 'Austin, TX'


def test_records_key_selects_the_right_list(built_pack, tmp_path):
    raw = tmp_path / 'raw.json'
    raw.write_text(
        json.dumps(
            {
                'places': [{'company_name': 'A', 'location': 'X'}],
                'meta': [{'count': 1}],
            }
        ),
        encoding='utf-8',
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


def test_build_outside_link_check_covers_shared_and_scripts(tmp_path):
    spec = importlib.util.spec_from_file_location(
        'agensi_build', AGENSI_ROOT / 'build.py'
    )
    build_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build_module)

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
    'folder,script',
    [
        ('local-lead-finder', 'leads_clean.py'),
        ('hiring-intel', 'jobs_clean.py'),
        ('social-discovery', 'social_clean.py'),
    ],
)
def test_skill_step_6_names_the_bundled_script(folder, script):
    text = (AGENSI_ROOT / 'pack' / folder / 'SKILL.md').read_text(encoding='utf-8')

    assert f'Run the bundled script `{script}`' in text
    assert 'python scripts/' not in text
    assert 'TODO(verify): confirm how the agent invokes bundled scripts' in text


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
