import sys
import json
import os
from apify_client import ApifyClientWrapper

TASKS_CONFIG_PATH = 'tasks.json'

def load_json_file(file_path: str):
    """Loads and parses a JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File not found at '{file_path}'")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Error: Could not decode JSON from '{file_path}'")
        sys.exit(1)

def main():
    """
    Main function to run an Apify task based on a command-line argument.
    """
    if len(sys.argv) != 2:
        print("Usage: python run_task.py \"<Task Name>\"")
        print("Example: python run_task.py \"Scrape Google Maps for Plumbers\"")
        sys.exit(1)

    task_name = sys.argv[1]

    # Load tasks configuration
    tasks_config = load_json_file(TASKS_CONFIG_PATH)

    # Find the specified task
    task = tasks_config.get(task_name)
    if not task:
        print(f"❌ Error: Task '{task_name}' not found in '{TASKS_CONFIG_PATH}'.")
        sys.exit(1)

    action_name = task.get('action')
    params_file = task.get('params_file')

    if not action_name or not params_file:
        print(f"❌ Error: Task '{task_name}' is misconfigured in '{TASKS_CONFIG_PATH}'.")
        sys.exit(1)

    # Load parameters for the action
    action_params = load_json_file(params_file)

    # Initialize Apify client using the official environment variable
    api_token = os.getenv('APIFY_TOKEN')
    if not api_token:
        print("❌ Error: APIFY_TOKEN environment variable not set.")
        sys.exit(1)
        
    client = ApifyClientWrapper(token=api_token)

    # Get the method from the client class corresponding to the action
    action_method = getattr(client, action_name, None)
    if not callable(action_method):
        print(f"❌ Error: Action '{action_name}' is not a valid method in ApifyClientWrapper.")
        sys.exit(1)

    # Execute the action with its parameters
    print(f"\n--- Executing Task: {task_name} ---")
    result = action_method(**action_params)
    print("--- Task Execution Finished ---")
    print(f"Result: {json.dumps(result, indent=2)}\n")


if __name__ == "__main__":
    main()


