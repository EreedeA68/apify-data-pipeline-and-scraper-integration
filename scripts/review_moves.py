import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MAPPING_PATH = REPO_ROOT / 'scripts' / 'mapping_preview.json'

# Actors we corrected earlier (targeted repair)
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


def natural_sort_key(s: str):
    return s


def main():
    data = json.loads(MAPPING_PATH.read_text())
    by_slug = {}
    for m in data.get('mappings', []):
        by_slug.setdefault(m['slug'], []).append(m)

    print('\nPer-actor review report:\n')
    any_issues = False
    for slug in TARGET_SLUGS:
        print(f"=== {slug} ===")
        mappings = by_slug.get(slug, [])
        desired = [m['new_name'] for m in mappings]
        inputs_dir = REPO_ROOT / 'inputs' / slug
        if not inputs_dir.exists():
            print(f"  WARNING: inputs dir not found: {inputs_dir}")
            any_issues = True
            print()
            continue
        current_files = sorted([p.name for p in inputs_dir.glob('*.json')], key=natural_sort_key)
        print(f"  current files ({len(current_files)}): {current_files}")
        print(f"  desired targets ({len(desired)}): {desired}")

        # Determine mapping suggestion
        # Case 1: all desired already exist
        existing_matches = [d for d in desired if (inputs_dir / d).exists()]
        missing = [d for d in desired if d not in current_files]
        if len(existing_matches) == len(desired):
            print("  All desired targets already exist — no action needed.")
            print()
            continue

        # If counts equal, propose one-to-one mapping by sorted order
        if len(current_files) == len(desired):
            print("  Suggested 1:1 mapping (by sorted order):")
            for src, dst in zip(current_files, desired):
                if src == dst:
                    note = "(already correct)"
                else:
                    note = ""
                print(f"    {src} -> {dst} {note}")
            print()
            continue

        # If there is exactly one current file but multiple desired: ambiguous
        if len(current_files) == 1 and len(desired) > 1:
            print("  AMBIGUOUS: single source file present but multiple desired targets.")
            print("  Current file:", current_files[0])
            print("  You need to either split this file into multiple example files, or choose which desired target it should become.")
            any_issues = True
            print()
            continue

        # If current_files < desired : missing files
        if len(current_files) < len(desired):
            print("  AMBIGUOUS: fewer current files than desired targets — missing example files.")
            any_issues = True
            # Suggest mapping for existing ones in order
            n = len(current_files)
            if n > 0:
                print("  Suggested mappings for existing files:")
                for src, dst in zip(current_files, desired[:n]):
                    print(f"    {src} -> {dst}")
            print()
            continue

        # If current_files > desired : extra files
        if len(current_files) > len(desired):
            print("  AMBIGUOUS: more current files than desired targets — extra files present.")
            any_issues = True
            print("  Suggested mappings for first N files:")
            for src, dst in zip(current_files, desired):
                print(f"    {src} -> {dst}")
            extras = current_files[len(desired):]
            print(f"  Extra files (left untouched unless confirmed): {extras}")
            print()
            continue

        print()

    if any_issues:
        print("Review above ambiguous cases and reply with confirmations or corrections.")
    else:
        print("All targeted actors look unambiguous — ready to apply the moves.")


if __name__ == '__main__':
    main()
