"""Generate input files from a bundle.

Usage:
  python tools/generate_inputs.py --bundle tests/inputs_bundle.json --split
  python tools/generate_inputs.py --bundle tests/inputs_bundle.json --merge --out tests/all_inputs.json

The script is safe: it won't overwrite existing files unless --force is provided.
"""
import argparse
import json
import os
from pathlib import Path


def load_bundle(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def split_bundle(bundle, out_dir='tests/inputs', force=False):
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for entry in bundle:
        filename = entry.get('filename') or f"{entry.get('id')}.json"
        filepath = os.path.join(out_dir, filename)
        if os.path.exists(filepath) and not force:
            print(f"Skipping existing {filepath} (use --force to overwrite)")
            continue
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(entry.get('payload', {}), f, indent=2)
        written.append(filepath)
        print(f"Wrote {filepath}")
    return written


def merge_bundle(bundle, out_file='tests/inputs/all_inputs.json', force=False):
    out_path = Path(out_file)
    if out_path.exists() and not force:
        raise FileExistsError(f"{out_file} already exists; use --force to overwrite")
    merged = {e.get('id'): e.get('payload') for e in bundle}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(merged, f, indent=2)
    print(f"Wrote merged inputs to {out_file}")
    return str(out_file)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', default='tests/inputs_bundle.json', help='Path to inputs bundle')
    parser.add_argument('--split', action='store_true', help='Split the bundle into individual files')
    parser.add_argument('--merge', action='store_true', help='Merge the bundle into a single JSON file')
    parser.add_argument('--out', help='Output path for --merge')
    parser.add_argument('--force', action='store_true', help='Overwrite existing files')

    args = parser.parse_args()

    bundle = load_bundle(args.bundle)
    if args.split:
        written = split_bundle(bundle, force=args.force)
        print(f"Split complete. {len(written)} files written.")
    if args.merge:
        out = args.out or 'tests/inputs/all_inputs.json'
        merge_bundle(bundle, out_file=out, force=args.force)


if __name__ == '__main__':
    main()
