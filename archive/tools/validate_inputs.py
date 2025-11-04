"""
Validate job mappings and inputs bundle.

Checks performed:
 - Every job in jobs.json has either params_file (existing) or params_key (bundle)
 - If params_file is present, file exists and is valid JSON
 - If params_key is present, the bundle exists and contains the key
 - Basic secret/PII scan for suspicious keys

Exit code 0 on success, non-zero on validation failures.
"""
import os
import sys
import json
from typing import List


SUSPICIOUS_KEYS = ['token', 'api_key', 'apiKey', 'password', 'secret', 'access_token', '@gmail.com', '@yahoo.com']


def load_json(path: str):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading JSON '{path}': {e}")
        return None


def scan_for_secrets(obj) -> List[str]:
    finds = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if any(sk.lower() == k.lower() for sk in SUSPICIOUS_KEYS if sk.isalpha()):
                finds.append(f"suspicious key: {k}")
            finds.extend(scan_for_secrets(v))
    elif isinstance(obj, list):
        for item in obj:
            finds.extend(scan_for_secrets(item))
    elif isinstance(obj, str):
        for sk in SUSPICIOUS_KEYS:
            if sk in obj:
                finds.append(f"suspicious string match: {sk}")
    return finds


def main():
    jobs = load_json('jobs.json')
    if jobs is None:
        sys.exit(2)

    # try loading bundle if present
    bundle = None
    for b in ['tests/inputs_bundle.json', 'tests/inputs/inputs_bundle.json']:
        if os.path.exists(b):
            bundle = load_json(b)
            if bundle is None:
                sys.exit(3)
            break

    errors = 0
    for job_name, job in jobs.items():
        pf = job.get('params_file')
        pk = job.get('params_key')
        if not pf and not pk:
            print(f"❌ Job '{job_name}' missing both params_file and params_key")
            errors += 1
            continue
        if pf:
            if not os.path.exists(pf):
                print(f"❌ Job '{job_name}' params_file not found: {pf}")
                errors += 1
            else:
                obj = load_json(pf)
                if obj is None:
                    errors += 1
                else:
                    finds = scan_for_secrets(obj)
                    for f in finds:
                        print(f"⚠️ {job_name}: {f} in {pf}")
        else:
            if bundle is None:
                print(f"❌ Job '{job_name}' refers to params_key but no bundle found on disk")
                errors += 1
            else:
                if pk not in bundle:
                    print(f"❌ Job '{job_name}' params_key '{pk}' not found in bundle")
                    errors += 1
                else:
                    finds = scan_for_secrets(bundle[pk])
                    for f in finds:
                        print(f"⚠️ {job_name}: {f} in bundle key {pk}")

    if errors:
        print(f"Validation failed: {errors} errors")
        sys.exit(4)
    print("Validation passed")


if __name__ == '__main__':
    main()
