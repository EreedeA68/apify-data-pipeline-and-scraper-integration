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
    args = parser.parse_args()

    data = json.loads(MAPPING_PATH.read_text())
    moves = []
    for m in data.get('mappings', []):
        slug = m['slug']
        if slug not in TARGET_SLUGS:
            continue
        new_name = m['new_name']
        new_path = Path(m['new_path'])
        # If new_path already exists, skip
        if new_path.exists():
            # nothing to do
            continue
        # Try to find a current file to move
        current = find_current_file(slug, new_name)
        if current is None:
            # fallback: use old_path if exists
            oldp = Path(m['old_path'])
            if oldp.exists():
                current = oldp
        if current is None:
            print(f"WARNING: No candidate file found to rename for slug={slug} -> target={new_name}")
            continue
        moves.append((current, new_path))

    if not moves:
        print("No moves planned — everything already matches desired names.")
        raise SystemExit(0)

    print("Planned git mv operations (dry-run):")
    for src, dst in moves:
        print(f"git mv '{src}' '{dst}'")

    if args.apply:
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
