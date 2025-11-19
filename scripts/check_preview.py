import json,os,re,sys

m="scripts/mapping_preview.json"
try:
    data=json.load(open(m,encoding='utf-8'))
except Exception as e:
    print("ERROR loading mapping_preview.json:", e)
    sys.exit(2)

mappings=data.get('mappings', [])

bases=[os.path.basename(item['new_path']) for item in mappings]
# global duplicate basenames (across different actor folders) are allowed; only flag duplicates inside same directory
dupes_global=[b for b in set(bases) if bases.count(b)>1]
dupes_same_dir=[]
from collections import defaultdict
by_dir=defaultdict(list)
for item in mappings:
    d=os.path.dirname(item['new_path'])
    by_dir[d].append(os.path.basename(item['new_path']))
for d, names in by_dir.items():
    for b in set(names):
        if names.count(b)>1:
            dupes_same_dir.append((d,b))
prob=[]
bad_names=[]
exists=[]

for item in mappings:
    new_basename = os.path.basename(item['new_path'])
    new_lower = new_basename.lower()
    token = new_basename.rsplit('.',1)[0]

    # missing .json
    if not new_lower.endswith('.json'):
        bad_names.append((item.get('slug'), item.get('old_name'), new_basename, 'missing-.json'))

    # numeric-only token or boolean-like
    if re.fullmatch(r'\d+(-\d+)?', token) or token.lower() in ('true','false'):
        prob.append((item.get('slug'), item.get('old_name'), new_basename, 'numeric-or-boolean'))

    # trailing dot, spaces, or unsafe characters
    if new_basename.endswith('.') or ' ' in new_basename:
        bad_names.append((item.get('slug'), item.get('old_name'), new_basename, 'trailing-dot-or-space'))

    if re.search(r"[^a-z0-9._-]", new_basename.lower()):
        # allow letters, digits, dot, underscore, hyphen
        # but flag other characters (e.g., commas, slashes)
        bad_names.append((item.get('slug'), item.get('old_name'), new_basename, 'unsafe-chars'))

    # target exists already (would overwrite)
    try:
        if os.path.exists(item['new_path']) and os.path.realpath(item['new_path']) != os.path.realpath(item['old_path']):
            exists.append((item['new_path'], item.get('slug')))
    except Exception:
        pass

print('TOTAL_MAPPINGS:', len(mappings))
print('DUPLICATE_TARGET_BASENAMES_GLOBAL (warning):', dupes_global)
print('DUPLICATE_TARGET_BASENAMES_SAME_DIR (error):', dupes_same_dir)
print('\nPROBLEMATIC_TOKENS (numeric/boolean):')
for p in prob[:200]:
    print(' ', p)
print('\nBAD_NAMES (missing .json / trailing dot / spaces / unsafe chars):')
for b in bad_names[:200]:
    print(' ', b)
print('\nTARGET_PATHS_ALREADT_EXIST (would overwrite):')
for e in exists[:200]:
    print(' ', e)

if dupes_same_dir or prob or bad_names or exists:
    print('\nSTATUS: ISSUES FOUND — review the lists above before applying.')
    sys.exit(1)
else:
    print('\nSTATUS: OK — preview looks clean.')
    sys.exit(0)
