import re, json, os

ROOT = os.path.dirname(os.path.dirname(__file__))
SCHEMA_PATH = os.path.join(ROOT, 'inputschema.txt')
JOBS_PATH = os.path.join(ROOT, 'jobs.json')
OUT_DIR = os.path.join(ROOT, 'docs')
ACTORS_DIR = os.path.join(OUT_DIR, 'actors')

os.makedirs(ACTORS_DIR, exist_ok=True)

with open(SCHEMA_PATH, encoding='utf-8') as f:
    s = f.read()

# Find header positions like ------"actor/id" ... or variants
header_re = re.compile(r'-{2,}[^\n\r\"]*\"([^\"]+)\"[^\n]*', re.I)
headers = list(header_re.finditer(s))

sections = []
for i, m in enumerate(headers):
    raw_actor = m.group(1).strip()
    # normalize captured actor ids: extract canonical pattern like owner/name
    nm = re.search(r'([a-z0-9_\-/]+\/[a-z0-9_\-/]+)', raw_actor, flags=re.I)
    actor = nm.group(1) if nm else raw_actor
    start = m.end()
    end = headers[i+1].start() if i+1 < len(headers) else len(s)
    content = s[start:end].strip()
    sections.append((actor, content))

# Helper to extract example JSON by finding the first '{' after 'example' or 'example for' marker

def extract_example(content):
    # locate 'example' marker
    idx = None
    low = content.lower()
    ex_pos = low.find('example')
    if ex_pos >= 0:
        idx = ex_pos
    else:
        # fallback: search for a JSON-like block
        brace_pos = content.find('{')
        if brace_pos >= 0:
            idx = brace_pos
    if idx is None:
        return None
    # from idx, find first '{'
    brace_start = content.find('{', idx)
    if brace_start == -1:
        return None
    # find matching closing brace
    depth = 0
    j = brace_start
    while j < len(content):
        if content[j] == '{':
            depth += 1
        elif content[j] == '}':
            depth -= 1
            if depth == 0:
                # extract substring
                json_text = content[brace_start:j+1]
                # try to load
                try:
                    return json.loads(json_text)
                except Exception:
                    # try to clean stray leading/trailing quotes and parse again
                    cleaned = json_text.strip().strip('"\'')
                    try:
                        return json.loads(cleaned)
                    except Exception:
                        return None
        j += 1
    return None

actor_entries = []
for actor, content in sections:
    example = extract_example(content)
    actor_entries.append({'actor_id': actor, 'schema_text': content, 'example': example})

# Merge sections that refer to the same actor_id (some files have separate 'example' header blocks)
merged = {}
for e in actor_entries:
    a = e['actor_id']
    if a not in merged:
        merged[a] = {'actor_id': a, 'schema_text': e['schema_text'], 'example': e['example']}
    else:
        # append schema text
        merged[a]['schema_text'] += '\n\n' + e['schema_text']
        # keep first non-null example
        if merged[a]['example'] is None and e['example'] is not None:
            merged[a]['example'] = e['example']

actor_entries = list(merged.values())

# Re-run example extraction on merged schema_text for entries missing examples
for e in actor_entries:
    if e.get('example') is None:
        e['example'] = extract_example(e.get('schema_text',''))

# Write actor_schemas.jsonl
os.makedirs(OUT_DIR, exist_ok=True)
jsonl_path = os.path.join(OUT_DIR, 'actor_schemas.jsonl')
with open(jsonl_path, 'w', encoding='utf-8') as out:
    for entry in actor_entries:
        out.write(json.dumps(entry, ensure_ascii=False) + '\n')

# Create per-actor README files (actor slug is actor_id with / -> __)
for entry in actor_entries:
    slug = entry['actor_id'].replace('/', '__')
    od = os.path.join(ACTORS_DIR, slug)
    os.makedirs(od, exist_ok=True)
    readme_path = os.path.join(od, 'README.md')
    with open(readme_path, 'w', encoding='utf-8') as r:
        r.write(f"# {entry['actor_id']}\n\n")
        r.write('This README was auto-generated from `inputschema.txt`. Please review and edit for clarity.\n\n')
        # Write a short parameter overview (first ~800 chars of schema_text)
        r.write('## Parameters and description (draft)\n\n')
        snippet = entry['schema_text'].strip()
        if len(snippet) > 800:
            r.write(snippet[:800] + '\n\n')
            r.write('... (truncated)\n\n')
        else:
            r.write(snippet + '\n\n')
        r.write('## Example input (draft)\n\n')
        if entry['example'] is not None:
            r.write('```json\n')
            r.write(json.dumps(entry['example'], indent=2, ensure_ascii=False) + '\n')
            r.write('```\n')
        else:
            r.write('_No example found in schema. Please add one._\n')

# Generate API payloads CSV and attempt XLSX
csv_path = os.path.join(OUT_DIR, 'api_payloads.csv')
with open(csv_path, 'w', encoding='utf-8') as c:
    c.write('job_key,actor_id,example_json\n')
    # Load jobs.json to map job keys to actor ids
    jobs = json.load(open(JOBS_PATH, encoding='utf-8'))
    for job_key, job_val in jobs.items():
        actor_id = job_val.get('actor_id')
        # find first example for this actor
        ex = next((e['example'] for e in actor_entries if e['actor_id'] == actor_id), None)
        ex_str = json.dumps(ex, ensure_ascii=False).replace('\n', ' ') if ex is not None else ''
        # escape double-quotes
        ex_str = ex_str.replace('"', '""')
        c.write(f'"{job_key}","{actor_id}","{ex_str}"\n')

# Attempt to write XLSX using openpyxl; if not available, skip and leave CSV
xlsx_path = os.path.join(OUT_DIR, 'api_payloads.xlsx')
try:
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = 'api_payloads'
    ws.append(['job_key', 'actor_id', 'example_json'])
    for job_key, job_val in jobs.items():
        actor_id = job_val.get('actor_id')
        ex = next((e['example'] for e in actor_entries if e['actor_id'] == actor_id), None)
        ex_str = json.dumps(ex, ensure_ascii=False) if ex is not None else ''
        ws.append([job_key, actor_id, ex_str])
    wb.save(xlsx_path)
    print('Wrote', jsonl_path, 'and per-actor README files, CSV and XLSX to', OUT_DIR)
except Exception as e:
    print('openpyxl not available or error creating xlsx, CSV written at', csv_path)
    print('Details:', e)
    print('Wrote', jsonl_path, 'and per-actor README files and CSV to', OUT_DIR)
