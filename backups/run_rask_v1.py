import sys
import json
import os
import datetime
from apify_client import ApifyClientWrapper

# --- configuration ---
ACTORS_CONFIG_PATH = 'actors.json'
FALLBACK_TASKS_PATH = 'tasks.json'
RESULTS_DIR = 'results'

def load_json_file(file_path: str, fatal: bool = True):
    """Loads and parses a JSON file.

    Returns the parsed JSON on success, None if the file doesn't exist and fatal=False,
    otherwise exits the process with an error message.
    """
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        if fatal:
            print(f"❌ Error: File not found at '{file_path}'")
            sys.exit(1)
        return None
    except json.JSONDecodeError:
        print(f"❌ Error: Could not decode JSON from '{file_path}'")
        sys.exit(1)

def main():
    """
    Main function to run the Apify job based on command-line arguments.
    """
    # 1. argument validation
    if len(sys.argv) != 3:
        print("Usage: python run_apify_jobs.py \"<Job Name>\" \"<path_to_input_file.json>\"")
        print("Example: python run_apify_jobs.py \"Google Maps Scraper\" \"inputs/gmaps_input.json\"")
        sys.exit(1)

    job_name = sys.argv[1]
    input_file_path = sys.argv[2]

    # 2. load actor configurations: try `actors.json`, then fall back to `tasks.json`.
    actors_config = load_json_file(ACTORS_CONFIG_PATH, fatal=False)
    used_config_source = None

    if actors_config is not None:
        used_config_source = ACTORS_CONFIG_PATH
    else:
        # Try fallback tasks.json which has a top-level `tasks` array
        tasks_cfg = load_json_file(FALLBACK_TASKS_PATH, fatal=False)
        if tasks_cfg and isinstance(tasks_cfg, dict) and 'tasks' in tasks_cfg:
            actors_config = tasks_cfg['tasks']
            used_config_source = FALLBACK_TASKS_PATH
        else:
            actors_config = []

    # 3. determine the actor_id to use. priority:
    #   1) APIFY_ACTOR_ID env var
    #   2) exact match by name in actors/tasks config
    #   3) if job_name already looks like an actor id (contains '/'), use it directly
    actor_id = os.getenv('APIFY_ACTOR_ID')
    if actor_id:
        print(f"Using actor id from APIFY_ACTOR_ID environment variable: {actor_id}")
    else:
        # search the loaded config for a matching name
        for actor in actors_config:
            # each entry may have keys like 'name' and 'actor_id' or 'actorid'
            name_key = 'name' if 'name' in actor else next((k for k in actor.keys() if 'name' in k), 'name')
            id_key = 'actor_id' if 'actor_id' in actor else next((k for k in actor.keys() if 'actor' in k.lower()), 'actor_id')
            try:
                if actor.get(name_key) == job_name:
                    actor_id = actor.get(id_key)
                    break
            except Exception:
                # ignore malformed entries
                continue

    # if still not found, accept job_name as actor id if it looks like one (contains a '/').
    if not actor_id and '/' in job_name:
        actor_id = job_name

    if not actor_id:
        if used_config_source:
            available = ', '.join([a.get('name', '<unnamed>') for a in actors_config if isinstance(a, dict)])
            print(f"❌ Error: Job '{job_name}' not found in '{used_config_source}'. Available jobs: {available}")
        else:
            print("❌ Error: No actors configuration found (tried 'actors.json' and 'tasks.json').")
            print("You can also pass an actor id directly as the first argument, or set APIFY_ACTOR_ID env var.")
        sys.exit(1)

    # 4. load the input for the actor run
    run_input = load_json_file(input_file_path)
    if not isinstance(run_input, dict):
        print(f"❌ Error: Loaded run input from '{input_file_path}' is not a JSON object/dictionary.")
        sys.exit(1)

    # 5. initialize apify client and run the actor
    # accept either APIFY_API_TOKEN or APIFY_TOKEN for backward compatibility
    api_token = os.getenv('APIFY_API_TOKEN') or os.getenv('APIFY_TOKEN')
    if not api_token:
        print("❌ Error: APIFY_API_TOKEN or APIFY_TOKEN environment variable not set.")
        sys.exit(1)

    used = 'APIFY_API_TOKEN' if os.getenv('APIFY_API_TOKEN') else 'APIFY_TOKEN'
    print(f"Using {used} for Apify authentication")

    client = ApifyClientWrapper(token=api_token)
    results = client.run_actor_and_get_results(actor_id=actor_id, run_input=run_input)

    # 6. save results to a file
    if results:
        if not os.path.exists(RESULTS_DIR):
            os.makedirs(RESULTS_DIR)
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_job_name = job_name.replace(" ", "_").lower()
        output_filename = f"{RESULTS_DIR}/results_{safe_job_name}_{timestamp}.json"
        
        with open(output_filename, 'w') as f:
            json.dump(results, f, indent=4)
            
        print(f"💾 Results successfully saved to '{output_filename}'")
    else:
        print("📉 No results were returned from the actor run.")

if __name__ == "__main__":
    main()

