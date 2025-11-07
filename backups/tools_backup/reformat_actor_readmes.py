#!/usr/bin/env python3
"""Reformat actor schema JSONL into tidy per-actor README files.

Reads: docs/actor_schemas.jsonl
Writes: docs/actors/<actor_slug>/README.md

Heuristics: looks for lines where the next lines are a known type and Required/Optional marker.
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / 'docs' / 'actor_schemas.jsonl'
OUT_DIR = ROOT / 'docs' / 'actors'
KNOWN_TYPES = {'array', 'string', 'integer', 'enum', 'boolean', 'object', 'object[]', 'number'}


def parse_schema_text(text):
    # Normalize newlines
    lines = [ln.rstrip() for ln in text.splitlines()]
    rows = []
    i = 0
    n = len(lines)
    # We support two common patterns in the free-form schema_text:
    # 1) paramName\nparamType\nRequired/Optional
    # 2) human label line\nparamName\nparamType\nRequired/Optional
    while i < n:
        # attempt pattern A: current line = name, next = type, next = req
        name = lines[i].strip()
        t = lines[i+1].strip() if i+1 < n else ''
        req = lines[i+2].strip() if i+2 < n else ''
        matched = False
        # default start index in case pattern A matches
        start_idx = i + 3
        if t.lower() in KNOWN_TYPES and req in ('Required', 'Optional'):
            matched = True
        else:
            # attempt pattern B: label, name, type, req
            if i+3 < n:
                maybe_name = lines[i+1].strip()
                maybe_t = lines[i+2].strip()
                maybe_req = lines[i+3].strip()
                if maybe_t.lower() in KNOWN_TYPES and maybe_req in ('Required', 'Optional'):
                    name = maybe_name
                    t = maybe_t
                    req = maybe_req
                    start_idx = i + 4
                    matched = True
        if not matched:
            i += 1
            continue

        # capture description: gather non-empty lines until a blank line followed by a new param, or until next param pattern
        j = start_idx
        desc_lines = []
        default = '—'
        # skip initial blanks
        while j < n and not lines[j].strip():
            j += 1
        while j < n:
            L = lines[j]
            # capture default value lines anywhere in the description
            if 'Default value of this property is' in L:
                m = re.search(r"Default value of this property is\s*\"?(.*?)\"?$", L)
                if m:
                    default = m.group(1).strip().strip('"')
            # stop if we detect the start of the next parameter (name + type + req) within next few lines
            lookahead = False
            for k in (1,2,3):
                if j+k+1 < n:
                    la_name = lines[j+k].strip()
                    la_type = lines[j+k+1].strip()
                    la_req = lines[j+k+2].strip() if j+k+2 < n else ''
                    if la_type.lower() in KNOWN_TYPES and la_req in ('Required', 'Optional'):
                        lookahead = True
                        break
            if lookahead:
                break
            desc_lines.append(L)
            j += 1

        # fallback: if no description lines captured, try to capture the next paragraph (first non-empty run)
        if not desc_lines:
            k = start_idx
            # find first non-empty block
            while k < n and not lines[k].strip():
                k += 1
            block = []
            while k < n and lines[k].strip():
                block.append(lines[k])
                k += 1
            if block:
                desc_lines = block

        desc = ' '.join([ln for ln in desc_lines]).strip() or '—'
        rows.append({'name': name, 'type': t, 'required': req, 'default': default, 'description': desc})
        i = j if j > i else i + 1
    return rows


def slug_for(actor_id: str) -> str:
    return actor_id.replace('/', '__')


def main():
    if not JSONL.exists():
        print('Missing', JSONL)
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(JSONL, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            actor_id = obj.get('actor_id')
            schema_text = obj.get('schema_text') or ''
            example = obj.get('example')
            rows = parse_schema_text(schema_text)
            slug = slug_for(actor_id)
            actor_dir = OUT_DIR / slug
            actor_dir.mkdir(parents=True, exist_ok=True)
            readme_path = actor_dir / 'README.md'
            with open(readme_path, 'w', encoding='utf-8') as out:
                out.write(f"# {actor_id}\n\n")
                out.write("This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.\n\n")
                out.write("## Parameters (draft)\n\n")
                if rows:
                    out.write("| name | type | required | default | description |\n")
                    out.write("| --- | --- | ---: | --- | --- |\n")
                    for r in rows:
                        name = r['name']
                        typ = r['type']
                        req = r['required']
                        default = r['default'] if r['default'] else '—'
                        desc = r['description'].replace('|', '\\|')
                        out.write(f"| {name} | {typ} | {req} | {default} | {desc} |\n")
                else:
                    out.write("_Could not parse structured parameters reliably. Full schema text included below for manual conversion._\n\n")
                    out.write("````text\n")
                    out.write(schema_text or '')
                    out.write("\n````\n\n")
                out.write('\n> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.\n\n')
                out.write('## Example input (draft)\n\n')
                if example:
                    ex_json = json.dumps(example, indent=2, ensure_ascii=False)
                    out.write('```json\n')
                    out.write(ex_json + '\n')
                    out.write('```\n')
                else:
                    out.write('_No parsed example found in schema. Please add one._\n')
                out.write('\n---\n\n')
                out.write('If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I\'ll update the prototype and then reformat the rest of the actor READMEs.\n')
            print('Wrote', readme_path)


if __name__ == '__main__':
    main()
