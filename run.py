# run.py
import os
import sys
import json
import argparse
from apify_wrapper import ApifyClientWrapper # Import the class
from typing import Union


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
    
    # Main parser
    parser = argparse.ArgumentParser(description="CLI Driver for the ApifyClientWrapper.")
    subparsers = parser.add_subparsers(dest="command", required=True, help="The command to execute.")

    # --- 'run' command ---
    run_parser = subparsers.add_parser("run", help="Run an actor and get results.")
    run_parser.add_argument("--actor_id", help="The ID of the actor to run (e.g., 'username/actor-name').",required=True)
    run_parser.add_argument("--input_json", help="Path to the input JSON file for the actor run.",required=True)
    run_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    run_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")

    # --- 'get-last-run' command ---
    get_parser = subparsers.add_parser("get-last-run", help="Get results from the last run of an actor.")
    get_parser.add_argument("actor_id", help="The ID of the actor.")
    get_parser.add_argument("--status", default='SUCCEEDED', help="The status of the run to fetch (default: SUCCEEDED).")
    get_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    get_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    
    # --- 'listen' command ---
    listen_parser = subparsers.add_parser("listen", help="Run an actor and listen to its events in real-time.")
    listen_parser.add_argument("actor_id", help="The ID of the actor to run.")
    listen_parser.add_params = listen_parser.add_argument("input_json", help="Path to the input JSON file for the actor run.")
    
    # --- 'create-webhook' command ---
    wh_parser = subparsers.add_parser("create-webhook", help="Create a webhook for an actor.")
    wh_parser.add_argument("actor_id", help="The ID of the actor.")
    wh_parser.add_argument("--url", required=True, help="The target URL for the webhook to send requests to.")
    wh_parser.add_argument("--events", nargs='+', required=True, 
                             help="List of event types (e.g., 'ACTOR.RUN.SUCCEEDED' 'ACTOR.RUN.FAILED').")

    return parser.parse_args()


if __name__ == "__main__":
    # 1. Get API Token
    api_token = os.getenv("APIFY_TOKEN")
    if not api_token:
        print("❌ Error: APIFY_TOKEN environment variable is not set.", file=sys.stderr)
        print("Please set it before running the script:", file=sys.stderr)
        print("  (Linux/macOS) export APIFY_TOKEN='your_token_here'", file=sys.stderr)
        print("  (Windows)     set APIFY_TOKEN='your_token_here'", file=sys.stderr)
        sys.exit(1)

    # 2. Initialize Client
    try:
        client = ApifyClientWrapper(token=api_token)
    except ValueError as e:
        print(f"❌ Error initializing client: {e}", file=sys.stderr)
        sys.exit(1)

    # 3. Parse arguments
    args = main()
    result = None

    # 4. Execute the correct command
    try:
        if args.command == "run":
            run_input = load_input_json(args.input_json)
            if run_input is not None:
                result = client.run_actor_and_get_results(
                    actor_id=args.actor_id,
                    run_input=run_input,
                    output_format=args.format,
                    results_dir=args.dir
                )

        elif args.command == "get-last-run":
            result = client.get_last_run_results(
                actor_id=args.actor_id,
                status=args.status,
                output_format=args.format,
                results_dir=args.dir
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
