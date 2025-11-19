import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / 'scripts' / 'slug_folder_map_vendor.json'
if not MAP.exists():
    print('Mapping file not found at', MAP)
    raise SystemExit(1)

mapping = json.loads(MAP.read_text())

moved = []
skipped = []
errors = []

for slug, folder in mapping.items():
    src = ROOT / 'inputs' / slug
    dst = ROOT / 'inputs' / folder
    if not src.exists():
        skipped.append((slug, 'src-missing'))
        print(f"SKIP: source missing: {src}")
        continue
    if dst.exists():
        skipped.append((slug, 'dst-exists'))
        print(f"SKIP: destination already exists, not overwriting: {dst}")
        continue
    try:
        dst_parent = dst.parent
        dst_parent.mkdir(parents=True, exist_ok=True)
        print(f"Moving: {src} -> {dst}")
        subprocess.run(['git', 'mv', str(src), str(dst)], check=True)
        moved.append((slug, str(src), str(dst)))
    except subprocess.CalledProcessError as e:
        errors.append((slug, str(e)))
        print(f"ERROR moving {src} -> {dst}: {e}")

if moved:
    try:
        msg = 'Rename actor input folders to vendor-prefixed human names (applied)'
        subprocess.run(['git', 'commit', '-m', msg], check=True)
        print('\nCommitted rename commit:')
        for m in moved:
            print(' -', m[1], '->', m[2])
    except subprocess.CalledProcessError as e:
        print('ERROR committing changes:', e)

print('\nSummary:')
print('Moved:', len(moved))
print('Skipped:', len(skipped))
print('Errors:', len(errors))
if skipped:
    for s in skipped:
        print(' SKIPPED:', s)
if errors:
    for e in errors:
        print(' ERROR:', e)
