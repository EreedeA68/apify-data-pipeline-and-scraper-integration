import sys
import json
import os
import datetime
from apify_client import ApifyClientWrapper

# --- Configuration ---
ACTORS_CONFIG_PATH = 'actors.json'
RESULTS_DIR = 'results'

def load_json_file(file_path: str):
    """Loads and parses a JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File not found at '{file_path}'")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Error: Could not decode JSON from '{file_path}'")
        sys.exit(1)

def main():
    """
    Main function to run the Apify job based on command-line arguments.
    """
    # 1. Argument validation
    if len(sys.argv) != 3:
        print("Usage: python run_apify_jobs.py \"<Job Name>\" \"<path_to_input_file.json>\"")
        print("Example: python run_apify_jobs.py \"Google Maps Scraper\" \"inputs/gmaps_input.json\"")
        sys.exit(1)

    job_name = sys.argv[1]
    input_file_path = sys.argv[2]

    # 2. Load actor configurations
    actors_config = load_json_file(ACTORS_CONFIG_PATH)
    
    # 3. Find the specified job in the config
    actor_id = None
    for actor in actors_config:
        if actor['name'] == job_name:
            actor_id = actor['actor_id']
            break
            
    if not actor_id:
        print(f"❌ Error: Job '{job_name}' not found in '{ACTORS_CONFIG_PATH}'.")
        sys.exit(1)

    # 4. Load the input for the actor run
    run_input = load_json_file(input_file_path)

    # 5. Initialize Apify client and run the actor
    api_token = os.getenv('APIFY_API_TOKEN')
    if not api_token:
        print("❌ Error: APIFY_API_TOKEN environment variable not set.")
        sys.exit(1)
        
    client = ApifyClientWrapper(token=api_token)
    results = client.run_actor(actor_id=actor_id, run_input=run_input)

    # 6. Save results to a file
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

