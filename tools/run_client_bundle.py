"""Run a client job bundle with minimal CLI complexity.

Examples:
  python tools/run_client_bundle.py --profile lead_gen --dry-run
  python tools/run_client_bundle.py --profile hiring_intel --example 1 --max-jobs 2

This helper wraps run.py so non-technical operators can run a profile with one command.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
RUNNER = REPO_ROOT / "run.py"
LOG_DIR = REPO_ROOT / "logs" / "client-bundle-runs"

PROFILES: Dict[str, List[str]] = {
    "lead_gen": [
        "businesses_without_websites_gmaps",
        "company_email_status_leads",
        "google_search_queries",
    ],
    "hiring_intel": [
        "linkedin_jobs_api_scrape",
        "linkedin_jobs_scrape",
        "indeed_jobs_query",
        "indeed_jobs_valig",
    ],
    "social_discovery": [
        "instagram_hashtag_scrape",
        "tiktok_hashtag_scrape",
        "facebook_posts_scrape",
        "linkedin_posts_search_scrape",
        "linkedin_post_comments_scrape",
    ],
    "local_research": [
        "google_places_restaurant",
        "upcoming_business_openings_gmaps",
        "businesses_without_websites_gmaps",
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run predefined client job bundles.")
    parser.add_argument("--profile", required=True, choices=sorted(PROFILES.keys()), help="Client profile to execute")
    parser.add_argument("--example", type=int, default=1, help="Example index for each job (default: 1)")
    parser.add_argument("--output-dir", default="results", help="Output directory passed to run.py (default: results)")
    parser.add_argument("--dry-run", action="store_true", help="Validate only, do not call live actor runs")
    parser.add_argument("--max-jobs", type=int, default=None, help="Optional limit for number of jobs to run")
    parser.add_argument("--python", default=sys.executable, help="Python executable to use")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    jobs = PROFILES[args.profile]
    if args.max_jobs is not None:
        jobs = jobs[: max(0, args.max_jobs)]

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    summary_path = LOG_DIR / f"bundle_{args.profile}_{timestamp}.json"

    summary = {
        "profile": args.profile,
        "timestamp_utc": timestamp,
        "dry_run": args.dry_run,
        "jobs": [],
    }

    print(f"Running profile: {args.profile}")
    print(f"Jobs queued: {len(jobs)}")

    for idx, job in enumerate(jobs, start=1):
        cmd = [
            args.python,
            str(RUNNER),
            "run",
            "--job",
            job,
            "--example",
            str(args.example),
            "--dir",
            args.output_dir,
        ]
        if args.dry_run:
            cmd.append("--dry-run")

        print(f"[{idx}/{len(jobs)}] {job}")
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )

        summary["jobs"].append(
            {
                "job": job,
                "return_code": proc.returncode,
                "stdout_tail": proc.stdout[-1200:],
                "stderr_tail": proc.stderr[-1200:],
            }
        )

    summary["success_count"] = sum(1 for j in summary["jobs"] if j["return_code"] == 0)
    summary["failure_count"] = len(summary["jobs"]) - summary["success_count"]

    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("Bundle complete.")
    print(f"Success: {summary['success_count']}  Failure: {summary['failure_count']}")
    print(f"Summary file: {summary_path}")

    return 0 if summary["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
