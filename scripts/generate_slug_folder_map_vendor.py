import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
mp = ROOT / 'scripts' / 'mapping_preview.json'
if not mp.exists():
    print('mapping_preview.json not found')
    raise SystemExit(1)

data = json.loads(mp.read_text())
slugs = sorted({m['slug'] for m in data['mappings']})

mapping = {}
seen = set()
for slug in slugs:
    # vendor-preserving: replace the '__' separator with '-' and sanitize underscores to hyphens
    candidate = slug.replace('__', '-').replace('_', '-').lower()
    # collapse multiple hyphens
    while '--' in candidate:
        candidate = candidate.replace('--', '-')
    candidate = candidate.strip('-')
    base = candidate
    i = 1
    while candidate in seen:
        candidate = f"{base}-{i}"
        i += 1
    mapping[slug] = candidate
    seen.add(candidate)

out = ROOT / 'scripts' / 'slug_folder_map_vendor.json'
out.write_text(json.dumps(mapping, indent=2))

for slug, folder in mapping.items():
    print(f"{slug}  ->  {folder}")
print('\nWrote proposed vendor-preserving mapping to', out)
