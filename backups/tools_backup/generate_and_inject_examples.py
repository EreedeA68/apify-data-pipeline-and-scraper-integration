#!/usr/bin/env python3
"""Generate example inputs per actor and inject them into per-actor README files.

- Reads: docs/actor_schemas.jsonl
- Writes: updates docs/actors/<slug>/README.md by appending/updating an '## Examples' section

Generates 6 examples per actor: canonical (from existing example or built), minimal (required only), maximal (all fields), safe (low-cost), edge-case, randomized variation.

All examples aim to be low-impact and safe for review. They are NOT executed automatically.
"""
import json
import re
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / 'docs' / 'actor_schemas.jsonl'
ACTORS_DIR = ROOT / 'docs' / 'actors'

KNOWN_TYPES = {'array', 'string', 'integer', 'enum', 'boolean', 'object', 'number'}


def parse_schema_text(text):
    lines = [ln.rstrip() for ln in (text or '').splitlines()]
    rows = []
    i = 0
    n = len(lines)
    # similar heuristics as reformat_actor_readmes.py
    while i < n:
        name = lines[i].strip()
        t = lines[i+1].strip() if i+1 < n else ''
        req = lines[i+2].strip() if i+2 < n else ''
        start_idx = i + 3
        matched = False
        if t.lower() in KNOWN_TYPES and req in ('Required', 'Optional'):
            matched = True
        else:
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
        # capture description & default & enum values
        j = start_idx
        desc_lines = []
        default = None
        enum_values = []
        while j < n:
            L = lines[j]
            if 'Default value of this property is' in L:
                m = re.search(r"Default value of this property is\s*\"?(.*?)\"?$", L)
                if m:
                    default = m.group(1).strip().strip('"')
            if L.startswith('Value options:') or L.startswith('Value options'):
                # read following value lines until blank
                k = j+1
                vals = []
                while k < n and lines[k].strip():
                    # match quoted value or bare word
                    mv = re.findall(r'\"([^\"]+)\"', lines[k])
                    if mv:
                        vals.extend(mv)
                    else:
                        # try to pick tokens
                        tok = lines[k].strip().strip('"').split()[0]
                        if tok:
                            vals.append(tok)
                    k += 1
                enum_values = vals
            # stop heuristics: detect next param
            if j+2 < n:
                nxt = lines[j+1].strip()
                nxt2 = lines[j+2].strip()
                if nxt.lower() in KNOWN_TYPES and nxt2 in ('Required', 'Optional'):
                    break
            desc_lines.append(L)
            j += 1
        desc = ' '.join([ln for ln in desc_lines]).strip() or None
        rows.append({'name': name, 'type': t, 'required': req, 'default': default, 'description': desc, 'enum': enum_values})
        i = j if j>i else i+1
    return rows


def sample_value_for(param):
    t = param['type'].lower()
    name = param['name']
    enum = param.get('enum') or []
    if enum:
        return enum[0]
    if t == 'string' or t == 'enum':
        # heuristics for common param names
        if 'url' in name.lower():
            if 'facebook' in name.lower():
                return 'https://www.facebook.com/humansofnewyork/'
            if 'instagram' in name.lower():
                return 'https://www.instagram.com/humansofny/'
            return 'https://example.com/'
        if 'date' in name.lower():
            return '2025-01-01'
        if 'query' in name.lower() or 'search' in name.lower() or 'keyword' in name.lower():
            return 'example'
        return 'example'
    if t == 'integer' or t == 'number':
        if 'limit' in name.lower() or 'per' in name.lower() or 'count' in name.lower() or 'max' in name.lower():
            return 1
        return 1
    if t == 'boolean':
        return False
    if t == 'array':
        # pick example element based on name
        if 'url' in name.lower() or 'urls' in name.lower():
            return ['https://example.com/']
        if 'hashtags' in name.lower() or 'profiles' in name.lower():
            return ['fyp']
        return []
    if t == 'object':
        return {}
    return None


def build_examples(rows, existing_example=None):
    # canonical
    examples = []
    if existing_example:
        examples.append(existing_example)
    else:
        # build canonical using a few likely fields
        canonical = {}
        for p in rows:
            if p['required'] == 'Required' or p['name'] in ('directUrls','startUrls','queries','hashtags','urls','usernames','postIds'):
                val = sample_value_for(p)
                if val is not None:
                    canonical[p['name']] = val
        if canonical:
            examples.append(canonical)
    # minimal (required-only)
    minimal = {}
    for p in rows:
        if p['required'] == 'Required':
            v = sample_value_for(p)
            if v is not None:
                minimal[p['name']] = v
    if minimal and (not examples or minimal != examples[0]):
        examples.append(minimal)
    # maximal (all fields)
    maximal = {}
    for p in rows:
        v = sample_value_for(p)
        if v is not None:
            maximal[p['name']] = v
    # enrich maximal: for arrays add two items
    for k,v in list(maximal.items()):
        if isinstance(v, list) and v == []:
            maximal[k] = [sample_value_for({'name':k,'type':'string'})]
    if maximal and maximal not in examples:
        examples.append(maximal)
    # safe: copy maximal but set limits to 1 and disable heavy downloads
    safe = dict(maximal)
    for p in rows:
        n = p['name']
        if 'limit' in n.lower() or 'resultsperpage' in n.lower() or 'resultsperpage' in n.lower() or 'max' in n.lower():
            if n in safe:
                safe[n] = 1
        if 'download' in n.lower() or 'should' in n.lower() and 'download' in n.lower():
            safe[n] = False
    if safe and safe not in examples:
        examples.append(safe)
    # edge-case: empty arrays and minimal numeric 0 where applicable
    edge = {}
    for p in rows:
        if p['type'].lower() == 'array':
            edge[p['name']] = []
        elif p['type'].lower() == 'integer':
            edge[p['name']] = 0
        elif p['type'].lower() == 'boolean':
            edge[p['name']] = False
        else:
            v = sample_value_for(p)
            if v is not None:
                edge[p['name']] = v
    if edge and edge not in examples:
        examples.append(edge)
    # randomized/fuzzed variant: mutate canonical
    if examples:
        base = examples[0]
        fuzz = dict(base)
        # pick a numeric field to bump
        for p in rows:
            if p['type'].lower() in ('integer','number'):
                if p['name'] in fuzz:
                    fuzz[p['name']] = max(1, int(fuzz.get(p['name'],1)) + 1)
        # change a string
        for p in rows:
            if p['type'].lower()=='string' and p['name'] in fuzz:
                fuzz[p['name']] = str(fuzz[p['name']]) + '_test'
                break
        if fuzz and fuzz not in examples:
            examples.append(fuzz)
    # ensure at most 6
    return examples[:6]


def pretty_json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False)


def inject_examples_into_readme(slug, actor_id, examples):
    readme = ACTORS_DIR / slug / 'README.md'
    if not readme.exists():
        print('Missing README for', slug)
        return
    text = readme.read_text(encoding='utf-8')
    # remove existing Examples section if present
    new_text = re.sub(r"## Examples[\s\S]*?(?:\n---\n|$)", '', text, flags=re.I)
    # build examples section
    ex_section = '\n## Examples\n\n'
    for idx, ex in enumerate(examples, start=1):
        ex_section += f"### Example {idx} — generated\n\n"
        ex_section += "```json\n"
        ex_section += pretty_json(ex) + '\n'
        ex_section += "```\n\n"
        # one-line note
        ex_section += f"_Purpose: {'auto-generated: minimal/edge/safe variant' if idx>1 else 'canonical or seed example'}._\n\n"
    ex_section += '\n---\n\n'
    # append before end or add
    final = new_text.strip() + '\n\n' + ex_section
    readme.write_text(final, encoding='utf-8')
    print('Injected examples into', readme)


def main():
    if not JSONL.exists():
        print('Missing', JSONL)
        return
    with open(JSONL, 'r', encoding='utf-8') as fh:
        for line in fh:
            if not line.strip():
                continue
            obj = json.loads(line)
            actor_id = obj.get('actor_id')
            schema_text = obj.get('schema_text') or ''
            existing_example = obj.get('example')
            rows = parse_schema_text(schema_text)
            slug = actor_id.replace('/', '__')
            examples = build_examples(rows, existing_example)
            # if no examples, create an empty minimal example
            if not examples:
                examples = [{}]
            inject_examples_into_readme(slug, actor_id, examples)

if __name__ == '__main__':
    main()
