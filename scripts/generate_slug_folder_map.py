import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
mp = ROOT / 'scripts' / 'mapping_preview.json'
if not mp.exists():
    print('mapping_preview.json not found')
    raise SystemExit(1)

data = json.loads(mp.read_text())
slugs = sorted({m['slug'] for m in data['mappings']})

def propose(slug):
    if '__' in slug:
        vendor, rest = slug.split('__', 1)
    else:
        vendor, rest = None, slug
    # sanitize: replace underscores with hyphens, collapse multiple hyphens, keep lowercase
    cand = rest.replace('_', '-').lower()
    # remove leading/trailing hyphens
    cand = cand.strip('-')
    # shorten some very long vendor-prefixed names by dropping repetitive vendor tokens
    # if cand startswith vendor name, drop it
    if vendor and cand.startswith(vendor.replace('_','-')):
        cand = cand[len(vendor):].lstrip('-')
    if not cand:
        cand = slug.replace('__','-').replace('_','-')
    return cand

mapping = {}
seen = {}
for slug in slugs:
    base = propose(slug)
    candidate = base
    # ensure unique
    if candidate in seen:
        # try prefixing vendor short name
        if '__' in slug:
            vendor = slug.split('__',1)[0]
            pref = (vendor.replace('_','-') + '-' + base).lower()
            if pref not in seen:
                candidate = pref
            else:
                # append numeric suffix
                i = 1
                while f"{base}-{i}" in seen:
                    i += 1
                candidate = f"{base}-{i}"
        else:
            i = 1
            while f"{base}-{i}" in seen:
                i += 1
            candidate = f"{base}-{i}"
    mapping[slug] = candidate
    seen[candidate] = slug

out = ROOT / 'scripts' / 'slug_folder_map.json'
out.write_text(json.dumps(mapping, indent=2))

# Print mapping in a friendly table
for slug, folder in mapping.items():
    print(f"{slug}  ->  {folder}")
print('\nWrote proposed mapping to', out)
