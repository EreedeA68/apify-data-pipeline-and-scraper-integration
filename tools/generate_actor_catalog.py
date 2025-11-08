#!/usr/bin/env python3
"""
Generate docs/actors_catalog.json and docs/ACTORS_CATALOG.md from
jobs.json and per-actor READMEs in docs/actors/.

This script is idempotent and conservative: it will try to parse examples
from fenced ```json blocks under the "## Examples" section of each README.
If parsing fails, the raw example is preserved as a string.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBS_PATH = ROOT / "jobs.json"
ACTORS_DIR = ROOT / "docs" / "actors"
OUT_JSON = ROOT / "docs" / "actors_catalog.json"
OUT_MD = ROOT / "docs" / "ACTORS_CATALOG.md"


def load_jobs_map():
    text = JOBS_PATH.read_text(encoding="utf-8")
    # tolerant: extract the JSON object between first '{' and the last '}'
    start = text.find('{')
    end = text.rfind('}')
    if start == -1 or end == -1:
        raise SystemExit(f"Could not locate JSON object in {JOBS_PATH}")
    obj = json.loads(text[start:end+1])
    actor_to_jobs = {}
    for job_key, job in obj.items():
        actor_id = job.get('actor_id')
        if not actor_id:
            continue
        actor_to_jobs.setdefault(actor_id, []).append(job_key)
    return actor_to_jobs


def parse_readme(path: Path):
    text = path.read_text(encoding='utf-8')
    # actor id: first heading like '# owner/actor-name'
    m = re.search(r'^#\s*(\S+/\S+)', text, flags=re.MULTILINE)
    actor_id = m.group(1) if m else None

    # short description: first paragraph after the header
    desc = None
    parts = re.split(r'\n##\s+', text)
    if parts:
        # take the section before the first '##' and remove header line
        intro = parts[0]
        lines = intro.splitlines()
        # drop the header line(s) starting with '#'
        lines = [l for l in lines if not l.strip().startswith('#')]
        # find first non-empty paragraph
        joined = '\n'.join(lines).strip()
        for para in re.split(r'\n\s*\n', joined):
            p = para.strip()
            if p:
                desc = p.splitlines()[0].strip()
                break

    # examples: find fenced ```json blocks after the '## Examples' header
    examples = []
    examples_sec = re.split(r'##\s+Examples', text, flags=re.IGNORECASE)
    if len(examples_sec) >= 2:
        after = examples_sec[1]
        # find all ```json ... ``` or ``` ... ``` blocks
        for m in re.finditer(r'```(?:json)?\n(.*?)\n```', after, flags=re.DOTALL | re.IGNORECASE):
            block = m.group(1).strip()
            # try to recover valid JSON
            parsed = None
            try:
                parsed = json.loads(block)
            except Exception:
                # attempt to locate first '{'..'}'
                s = block.find('{')
                e = block.rfind('}')
                if s != -1 and e != -1 and e > s:
                    try:
                        cand = block[s:e+1]
                        parsed = json.loads(cand)
                    except Exception:
                        parsed = None
            examples.append(parsed if parsed is not None else block)

    return {
        'actor_id': actor_id,
        'description': desc or '',
        'examples': examples,
    }


def build_catalog():
    jobs_map = load_jobs_map()
    entries = []
    ACTORS_DIR.mkdir(parents=True, exist_ok=True)
    for child in sorted(ACTORS_DIR.iterdir()):
        readme = child / 'README.md'
        if not readme.exists():
            continue
        slug = child.name
        parsed = parse_readme(readme)
        actor_id = parsed['actor_id'] or slug.replace('__', '/')
        jobs = jobs_map.get(actor_id, [])
        entry = {
            'slug': slug,
            'actor_id': actor_id,
            'jobs': jobs,
            'description': parsed['description'],
            'examples': parsed['examples'],
        }
        entries.append(entry)

    # write JSON
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding='utf-8')

    # write a human-readable markdown catalog
    lines = ['# Actors catalog', '', 'This file is generated from `jobs.json` and `docs/actors/*/README.md`.', '']
    lines.append('| slug | actor_id | jobs | description | example_preview |')
    lines.append('|---|---|---|---|---|')
    for e in entries:
        preview = ''
        if e['examples']:
            ex = e['examples'][0]
            if isinstance(ex, str):
                preview = ex.replace('\n', ' ')[:240]
            else:
                preview = json.dumps(ex, ensure_ascii=False)[:240]
        jobs_cell = ', '.join(e['jobs']) if e['jobs'] else ''
        desc = e['description'].replace('|', '\\|') if e['description'] else ''
        lines.append(f"| {e['slug']} | {e['actor_id']} | {jobs_cell} | {desc} | {preview} |")

    OUT_MD.write_text('\n'.join(lines), encoding='utf-8')
    print(f"Wrote {OUT_JSON} and {OUT_MD}")


if __name__ == '__main__':
    build_catalog()
