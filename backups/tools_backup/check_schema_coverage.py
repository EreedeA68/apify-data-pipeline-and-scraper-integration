import json, re
s = open('inputschema.txt', encoding='utf-8').read()
# extract quoted actor-like strings
matches = re.findall(r'"([a-z0-9_\-/]+\/[a-z0-9_\-/]+)"', s, flags=re.I)
matches_unique = sorted(set(matches))
print('Found quoted actor-like strings:', len(matches_unique))
for m in matches_unique:
    print(m)

j = json.load(open('jobs.json'))
ids = sorted({v['actor_id'] for v in j.values()})
print('\nJobs actor ids ({}):'.format(len(ids)))
for a in ids:
    print(a)

print('\nComparison:')
for a in ids:
    print(a, 'IN_SCHEMA' if a in matches_unique else 'NOT_IN_SCHEMA')

# Also print any quoted strings in schema that are not in jobs
extras = [m for m in matches_unique if m not in ids]
print('\nQuoted strings in schema not present in jobs.json ({}):'.format(len(extras)))
for e in extras:
    print(e)

# Show lines count and header-like lines
lines = s.splitlines()
headers = [l for l in lines if '-----' in l and '/' in l]
print('\nlines=', len(lines), 'header-like lines=', len(headers))
for h in headers[:60]:
    print(h)
