import argparse
import json
import os
from pathlib import Path

TARGET_SLUGS = [
    "apify__facebook-posts-scraper",
    "apify__instagram-scraper",
    "apimaestro__linkedin-post-comments-replies-engagements-scraper-no-cookies",
    "apimaestro__linkedin-profile-batch-scraper-no-cookies-required",
    "curious_coder__linkedin-jobs-scraper",
    "borderline__indeed-scraper",
    "valig__indeed-jobs-scraper",
    "microworlds__leads-generator",
    "clockworks__tiktok-scraper",
]

REPO_ROOT = Path(__file__).resolve().parents[1]
MAPPING_PATH = REPO_ROOT / "scripts" / "mapping_preview.json"


def find_current_file(slug: str, desired_name: str):
    dirpath = REPO_ROOT / "inputs" / slug
    if not dirpath.exists():
        return None
    # if desired already exists, nothing to move
    desired_path = dirpath / desired_name
    if desired_path.exists():
        return None
    # prefer old example-*.json if present
    for p in dirpath.glob('example-*.json'):
        return p
    # otherwise take any .json that's not desired
    for p in dirpath.glob('*.json'):
        if p.name != desired_name:
            return p
    return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true', help='Perform git mv and commit')
    parser.add_argument('--yes', action='store_true', help='Bypass interactive confirmation (use with care)')
    args = parser.parse_args()

    data = json.loads(MAPPING_PATH.read_text())
    # Build per-slug planned mappings and then assign unique current files to targets
    from collections import defaultdict

    planned_by_slug = defaultdict(list)
    for m in data.get('mappings', []):
        slug = m['slug']
        if slug not in TARGET_SLUGS:
            continue
        planned_by_slug[slug].append(m)

    moves = []
    for slug, mappings in planned_by_slug.items():
        dirpath = REPO_ROOT / 'inputs' / slug
        if not dirpath.exists():
            print(f"WARNING: inputs directory missing for slug={slug}")
            continue

        # Build list of desired target paths (skip ones that already exist)
        desired = []
        for m in sorted(mappings, key=lambda x: x['new_name']):
            dst = Path(m['new_path'])
            if dst.exists():
                # nothing to do for this target
                continue
            desired.append(dst)

        if not desired:
            continue

        # Collect candidate source files (prefer example-*.json in sorted order)
        candidates = sorted(list(dirpath.glob('example-*.json'))) or sorted([p for p in dirpath.glob('*.json') if p.suffix == '.json'])

        # Remove any candidates that are already target paths (defensive)
        candidates = [p for p in candidates if p not in desired]

        # If we still have fewer candidates than desired, try using old_path entries
        if len(candidates) < len(desired):
            for m in mappings:
                oldp = Path(m['old_path'])
                if oldp.exists() and oldp not in candidates and oldp not in desired:
                    candidates.append(oldp)

        if len(candidates) < len(desired):
            print(f"WARNING: Not enough candidate files to rename for slug={slug} (have {len(candidates)}, need {len(desired)})")
            # fall back to pairing as many as possible

        # Pair candidates -> desired by sorted order to produce one-to-one moves
        for src, dst in zip(sorted(candidates), desired):
            moves.append((src, dst))

    if not moves:
        print("No moves planned — everything already matches desired names.")
        raise SystemExit(0)

    print("Planned git mv operations (dry-run):")
    for src, dst in moves:
        print(f"git mv '{src}' '{dst}'")

    if args.apply:
        if not args.yes:
            confirm = input("Apply these moves? Type YES to proceed: ")
            if confirm.strip() != 'YES':
                print("Aborted by user.")
                raise SystemExit(1)
        import subprocess
        for src, dst in moves:
            dst.parent.mkdir(parents=True, exist_ok=True)
            print(f"Moving: {src} -> {dst}")
            subprocess.run(["git", "mv", str(src), str(dst)], check=True)
        # commit
        subprocess.run(["git", "commit", "-m", "Rename example input files to descriptive names (targeted repair)"], check=True)
        print("All moves applied and committed.")
