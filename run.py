# run.py
import os
import sys
import json
import argparse
from pathlib import Path
from apify_wrapper import ApifyClientWrapper # Import the class
from typing import Union

# inputs & results root
REPO_ROOT = Path(__file__).resolve().parent
INPUTS_ROOT = REPO_ROOT / 'tests' / 'inputs'
RESULTS_ROOT = REPO_ROOT / 'results'


def load_input_json(filepath: str) -> Union[dict, None]:
    """Safely loads a JSON file from a given path."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: Input JSON file not found at '{filepath}'", file=sys.stderr)
        return None
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in file '{filepath}'. Check syntax.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"❌ Error loading JSON file: {e}", file=sys.stderr)
        return None

def main():
    """Main function to parse arguments and call the wrapper."""
    
    # main parser
    parser = argparse.ArgumentParser(description="CLI Driver for the ApifyClientWrapper.")
    subparsers = parser.add_subparsers(dest="command", required=True, help="The command to execute.")

    # --- 'run' command ---
    # new behavior: run by job name using a mapping file (jobs.json by default).
    run_parser = subparsers.add_parser("run", help="Run a named job from a jobs file and get results.")
    run_parser.add_argument("--job", help="The job name as defined in the jobs file (e.g., 'input_01_instagram_hashtag').")
    run_parser.add_argument("--jobs-file", default='jobs.json', help="Path to the jobs mapping file (default: jobs.json)")
    # backwards-compatible direct mode (actor_id + input_json). if provided, these will be used
    # when --job is not supplied.
    run_parser.add_argument("--actor_id", help="(Backwards-compatible) The ID of the actor to run (e.g., 'username/actor-name').")
    run_parser.add_argument("--input_json", help="(Backwards-compatible) Path to the input JSON file for the actor run.")
    run_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    run_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    run_parser.add_argument('--example', type=int, default=None, help='Example index (1-based) to use from tests/inputs/<actor_slug>/example-<n>.json')
    run_parser.add_argument('--overwrite', action='store_true', help='If set, remove prior result/manifest files for this actor/example before saving the new result')
    run_parser.add_argument("--max-items", type=int, default=None, help="Limit number of items to fetch (passed to wrapper).")

    # --- 'get-last-run' command ---
    get_parser = subparsers.add_parser("get-last-run", help="Get results from the last run of an actor.")
    get_parser.add_argument("actor_id", help="The ID of the actor.")
    get_parser.add_argument("--status", default='SUCCEEDED', help="The status of the run to fetch (default: SUCCEEDED).")
    get_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    get_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    get_parser.add_argument("--max-items", type=int, default=None, help="Limit number of items to fetch when retrieving last run results.")
    
    # --- 'listen' command ---
    listen_parser = subparsers.add_parser("listen", help="Run an actor and listen to its events in real-time.")
    listen_parser.add_argument("actor_id", help="The ID of the actor to run.")
    listen_parser.add_argument("input_json", help="Path to the input JSON file for the actor run.")
    
    # --- 'create-webhook' command ---
    wh_parser = subparsers.add_parser("create-webhook", help="Create a webhook for an actor.")
    wh_parser.add_argument("actor_id", help="The ID of the actor.")
    wh_parser.add_argument("--url", required=True, help="The target URL for the webhook to send requests to.")
    wh_parser.add_argument("--events", nargs='+', required=True, 
                             help="List of event types (e.g., 'ACTOR.RUN.SUCCEEDED' 'ACTOR.RUN.FAILED').")

    # --- 'catalog' command ---
    # this replaces a simple --list flag. it lists job names from a jobs mapping file.
    catalog_parser = subparsers.add_parser("catalog", help="Show available jobs from a jobs file.")
    catalog_parser.add_argument("--jobs-file", default='jobs.json', help="Path to the jobs mapping file (default: jobs.json)")
    catalog_parser.add_argument("--show-actors", action='store_true', help="Also show actor ids alongside job names.")

    return parser.parse_args()


if __name__ == "__main__":
    # 1. get api token (accept either APIFY_TOKEN or APIFY_API_TOKEN)
    api_token = os.getenv("APIFY_TOKEN") or os.getenv("APIFY_API_TOKEN")
    if not api_token:
        print("❌ Error: APIFY_TOKEN or APIFY_API_TOKEN environment variable is not set.", file=sys.stderr)
        print("Please set it before running the script:", file=sys.stderr)
        print("  (Linux/macOS) export APIFY_TOKEN='your_token_here'", file=sys.stderr)
        print("  (Windows)     set APIFY_TOKEN='your_token_here'", file=sys.stderr)
        sys.exit(1)
    else:
        used = 'APIFY_TOKEN' if os.getenv('APIFY_TOKEN') else 'APIFY_API_TOKEN'
        print(f"Using {used} for Apify authentication")

    # 2. initialize client
    try:
        client = ApifyClientWrapper(token=api_token)
    except ValueError as e:
        print(f"❌ Error initializing client: {e}", file=sys.stderr)
        sys.exit(1)

    # 3. parse arguments
    args = main()
    result = None

    # 4. execute the correct command
    try:
        if args.command == "run":
                # Load the jobs mapping and lookup the requested job
                try:
                    with open(args.jobs_file, 'r', encoding='utf-8') as jf:
                        jobs_map = json.load(jf)
                except FileNotFoundError:
                    print(f"❌ Error: Jobs file not found at '{args.jobs_file}'", file=sys.stderr)
                    sys.exit(1)
                except json.JSONDecodeError:
                    print(f"❌ Error: Could not decode JSON from '{args.jobs_file}'", file=sys.stderr)
                    sys.exit(1)

                # Determine mode: mapped job (preferred) or direct mode (backwards-compatible)
                if args.job:
                    job_name = args.job
                    job = jobs_map.get(job_name)
                    if not job:
                        print(f"❌ Error: Job '{job_name}' not found in '{args.jobs_file}'", file=sys.stderr)
                        sys.exit(1)

                    actor_id = job.get('actor_id')
                    params_file = job.get('params_file')
                    run_input = None
                    # Enforce per-job input files. Do not support bundle/params_key.
                    if not actor_id or not params_file:
                        print(f"❌ Error: Job '{job_name}' must contain 'actor_id' and 'params_file' fields.", file=sys.stderr)
                        sys.exit(1)

                    # If user specified an example index, prefer that example file under tests/inputs/<actor_slug>/
                    run_input = None
                    if args.example:
                        actor_slug = actor_id.replace('/', '__')
                        example_path = INPUTS_ROOT / actor_slug / f'example-{args.example}.json'
                        if not example_path.exists():
                            # try to auto-populate examples using tools.cli if available
                            try:
                                import tools.cli as tools_cli
                                ns = argparse.Namespace(use_archived=False, actor=actor_slug, count=6, force=False, dry_run=False)
                                tools_cli.cmd_populate_examples(ns)
                            except Exception:
                                pass
                        if example_path.exists():
                            run_input = load_input_json(str(example_path))
                            if run_input is None:
                                sys.exit(1)
                    if run_input is None:
                        run_input = load_input_json(params_file)
                        if run_input is None:
                            sys.exit(1)
                else:
                    # Backwards-compatible path: require both actor_id and input_json
                    if not args.actor_id or not args.input_json:
                        print("❌ Error: Either --job or both --actor_id and --input_json must be provided.", file=sys.stderr)
                        sys.exit(1)
                    actor_id = args.actor_id
                    run_input = load_input_json(args.input_json)
                    if run_input is None:
                        sys.exit(1)

                # Execute the run (live by default)
                result = client.run_actor_and_get_results(
                    actor_id=actor_id,
                    run_input=run_input,
                    output_format=args.format,
                    results_dir=args.dir,
                    max_items=args.max_items
                )
                # persist a copy of the result in results/<actor_slug>/ with metadata
                try:
                    actor_slug = actor_id.replace('/', '__')
                    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
                    dest_dir = RESULTS_ROOT / actor_slug
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    ts = __import__('datetime').datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
                    ex_part = f"_example-{args.example}" if args.example else ''
                    # If overwrite requested, delete existing matching files for this actor/example
                    if getattr(args, 'overwrite', False):
                        try:
                            pattern = f"{actor_slug}{ex_part}_*.json"
                            for p in dest_dir.glob(pattern):
                                try:
                                    p.unlink()
                                except Exception:
                                    pass
                            # also remove manifests for this actor (same timestamp patterns)
                            manifest_pattern = f"manifest_{actor_slug}_*.json"
                            for m in dest_dir.glob(manifest_pattern):
                                try:
                                    m.unlink()
                                except Exception:
                                    pass
                        except Exception:
                            pass

                    out_name = f"{actor_slug}{ex_part}_{ts}.json"
                    out_path = dest_dir / out_name
                    with out_path.open('w', encoding='utf-8') as fh:
                        json.dump(result, fh, ensure_ascii=False, indent=2)
                    # write manifest
                    manifest = {
                        'actor_id': actor_id,
                        'actor_slug': actor_slug,
                        'example': args.example,
                        'timestamp': ts,
                        'result_file': str(out_path)
                    }
                    manifest_path = dest_dir / f'manifest_{actor_slug}_{ts}.json'
                    with manifest_path.open('w', encoding='utf-8') as fh:
                        json.dump(manifest, fh, ensure_ascii=False, indent=2)
                    print('Saved run result to', out_path)
                except Exception as e:
                    print('Warning: failed to save run result copy:', e)

        elif args.command == "get-last-run":
            result = client.get_last_run_results(
                actor_id=args.actor_id,
                status=args.status,
                output_format=args.format,
                results_dir=args.dir,
                max_items=args.max_items
            )

        elif args.command == "listen":
            run_input = load_input_json(args.input_json)
            if run_input is not None:
                result = client.listen_to_run_events(
                    actor_id=args.actor_id,
                    run_input=run_input
                )

        elif args.command == "create-webhook":
            result = client.create_webhook(
                actor_id=args.actor_id,
                event_types=args.events,
                request_url=args.url
            )
            
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

    # 5. Print the final summary
    if result:
        print("\n--- Summary ---")
        print(json.dumps(result, indent=2))
    else:
        print("Script finished, but no summary was generated (check for errors above).", file=sys.stderr)
        sys.exit(1)
