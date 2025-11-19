import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
mp=ROOT / 'scripts' / 'mapping_preview.json'
if not mp.exists():
    print('mapping_preview.json not found at', mp)
    raise SystemExit(1)

data=json.loads(mp.read_text())
by_slug={}
for m in data['mappings']:
    by_slug.setdefault(m['slug'], []).append(m['new_name'])

results={}
for slug, expected in by_slug.items():
    dirp=ROOT / 'inputs' / slug
    if not dirp.exists():
        results[slug] = {'error':'missing_dir','expected':sorted(expected),'actual':[]}
        continue
    actual=[p.name for p in dirp.glob('*.json')]
    missing=[n for n in expected if n not in actual]
    extra=[a for a in actual if a not in expected]
    results[slug]={'missing':sorted(missing),'extra':sorted(extra),'expected':sorted(expected),'actual':sorted(actual)}

# Print only mismatches
mismatch_count=0
for slug, info in sorted(results.items()):
    if info.get('error') or info['missing'] or info['extra']:
        mismatch_count+=1
        print(f"\n=== {slug} ===")
        if info.get('error'):
            print('ERROR:', info['error'])
        if info['missing']:
            print('Missing expected files:')
            for n in info['missing']:
                print('  -', n)
        if info['extra']:
            print('Extra/unexpected files present:')
            for n in info['extra']:
                print('  -', n)
        # print current actual for context
        print('Actual files:')
        for n in info['actual']:
            print('  -', n)

print(f"\nChecked {len(by_slug)} slugs; {mismatch_count} slugs have mismatches.")
