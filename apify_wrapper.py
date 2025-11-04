import os
import json
import csv
import asyncio
from typing import Optional
import sys
import importlib

# import the installed 'apify_client' package while avoiding local shadowing.
# if a local 'apify_client.py' file exists in the repo root it would normally
# shadow the installed package. temporarily remove the repo root from sys.path
# while importing to ensure we get the package from the environment.
_cwd = os.path.abspath(os.path.dirname(__file__))
_removed_cwd = False
if _cwd in sys.path:
    try:
        sys.path.remove(_cwd)
        _removed_cwd = True
    except ValueError:
        _removed_cwd = False

try:
    _apify_pkg = importlib.import_module('apify_client')
    ApifyClient = getattr(_apify_pkg, 'ApifyClient')
finally:
    if _removed_cwd:
        sys.path.insert(0, _cwd)

class ApifyClientWrapper:
    """
    An advanced wrapper for the ApifyClient to handle various tasks like
    running actors, listening to events via websockets, and managing webhooks.
    """
    def __init__(self, token: str):
        if not token:
            raise ValueError("Apify API token is required.")
    # the client automatically reads the APIFY_TOKEN env var if token is none,
    # but we check for it explicitly in the run script for better error messages.
        self.sync_client = ApifyClient(token)
        # Async client is needed for websockets
        self.async_client = ApifyClient(token)
    #self.async_client = ApifyClient(token, api_url=self.sync_client.api_url)

    def _save_results(self, dataset_items: list, base_filename: str, output_format: str = 'json', results_dir: str = 'results'):
        """Helper function to save dataset items to a file."""
        if not dataset_items:
            print("∅ No items to save.")
            return None

        if not os.path.exists(results_dir):
            os.makedirs(results_dir)
        
        filepath = os.path.join(results_dir, f"{base_filename}.{output_format}")

        if output_format == 'csv':
            # for csv, we need to handle potentially nested data
            headers = set()
            for item in dataset_items:
                headers.update(item.keys())
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=sorted(list(headers)))
                writer.writeheader()
                for item in dataset_items:
                    # stringify nested json/lists for csv compatibility
                    for key, value in item.items():
                        if isinstance(value, (dict, list)):
                            item[key] = json.dumps(value)
                    writer.writerow(item)
        else: # default to json
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(dataset_items, f, indent=4)
        
        print(f"💾 Results saved to '{filepath}'")
        return filepath


    def _stream_results(self, dataset_iterator, base_filename: str, output_format: str = 'jsonl', results_dir: str = 'results', max_items: Optional[int] = None):
        """Stream dataset items to disk. Defaults to JSONL for streaming.

        dataset_iterator should be an iterable (generator or iterator) that yields items.
        """
        count = 0
        if not os.path.exists(results_dir):
            os.makedirs(results_dir)

        filepath = os.path.join(results_dir, f"{base_filename}.{output_format}")

        if output_format == 'json':
            # Stream a JSON array without materializing the whole list
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('[')
                first = True
                for item in dataset_iterator:
                    if max_items is not None and count >= max_items:
                        break
                    if not first:
                        f.write(',\n')
                    else:
                        first = False
                    json.dump(item, f, ensure_ascii=False)
                    count += 1
                f.write(']')
        else:
            # default to jsonl
            with open(filepath, 'w', encoding='utf-8') as f:
                for item in dataset_iterator:
                    if max_items is not None and count >= max_items:
                        break
                    f.write(json.dumps(item, ensure_ascii=False) + '\n')
                    count += 1

        print(f"💾 Results streamed to '{filepath}' ({count} items)")
        return filepath, count


    def run_actor_and_get_results(self, actor_id: str, run_input: dict, output_format: str = 'json', results_dir: str = 'results', max_items: Optional[int] = None):
        """
        Starts an actor, waits for it to finish, and saves results to a file.
        """
        print(f"🚀 Starting actor: {actor_id}")
        try:
            run = self.sync_client.actor(actor_id).call(run_input=run_input)
            print(f"✅ Actor run started. Run ID: {run['id']}. Waiting for results...")

            # Get an iterator for dataset items. The Apify SDK exposes iterate_items()
            dataset_iter = self.sync_client.dataset(run['defaultDatasetId']).iterate_items()

            safe_actor_name = actor_id.replace('/', '_')
            base_filename = f"{safe_actor_name}_results_{run['id']}"

            # If output_format is 'csv' we still need to materialize headers/rows.
            if output_format == 'csv':
                # materialize into a small list then write CSV (CSV can't be easily streamed without headers)
                dataset_items = list(dataset_iter)
                print(f"🏁 Actor run finished. Fetched {len(dataset_items)} items.")
                filepath = self._save_results(dataset_items, base_filename, output_format, results_dir)
                return {"status": "success", "item_count": len(dataset_items), "file": filepath, "run_id": run['id']}
            else:
                # Stream JSON or JSONL to disk to avoid loading everything into memory
                filepath, count = self._stream_results(dataset_iter, base_filename, output_format='jsonl' if output_format == 'jsonl' else 'json', results_dir=results_dir, max_items=max_items)
                print(f"🏁 Actor run finished. Fetched {count} items.")
                return {"status": "success", "item_count": count, "file": filepath, "run_id": run['id']}
        except Exception as e:
            print(f"❌ An error occurred during actor run: {e}")
            return {"status": "error", "message": str(e)}

    def get_last_run_results(self, actor_id: str, status: str = 'SUCCEEDED', output_format: str = 'json', results_dir: str = 'results', max_items: Optional[int] = None):
        """
        Retrieves the dataset from the last run of an actor with a given status.
        """
        print(f"🔎 Searching for last '{status}' run of actor: {actor_id}")
        try:
            last_run = self.sync_client.actor(actor_id).last_run(status=status)
            if not last_run:
                print(f"∅ No run with status '{status}' found for actor '{actor_id}'.")
                return {"status": "not_found"}
            
            run_id = last_run['id']
            print(f"✅ Found last run. Run ID: {run_id}. Fetching results...")
            
            dataset_id = last_run['defaultDatasetId']
            # Stream the results instead of materializing them
            dataset_iter = self.sync_client.dataset(dataset_id).iterate_items()
            safe_actor_name = actor_id.replace('/', '_')
            base_filename = f"{safe_actor_name}_last_run_results_{run_id}"
            if output_format == 'csv':
                dataset_items = list(dataset_iter)
                print(f"🏁 Fetched {len(dataset_items)} items.")
                filepath = self._save_results(dataset_items, base_filename, output_format, results_dir)
                return {"status": "success", "item_count": len(dataset_items), "file": filepath, "run_id": run_id}
            else:
                filepath, count = self._stream_results(dataset_iter, base_filename, output_format='jsonl' if output_format == 'jsonl' else 'json', results_dir=results_dir, max_items=max_items)
                return {"status": "success", "item_count": count, "file": filepath, "run_id": run_id}
        except Exception as e:
            print(f"❌ An error occurred while fetching last run results: {e}")
            return {"status": "error", "message": str(e)}

    def listen_to_run_events(self, actor_id: str, run_input: dict):
        """
        Runs an actor and listens to its lifecycle events in real-time using websockets.
        """
        print(f"📡 Preparing to run and listen to actor: {actor_id}")
        return asyncio.run(self._listen_to_run_events_async(actor_id, run_input))

    async def _listen_to_run_events_async(self, actor_id: str, run_input: dict):
        """Async helper for listening to events."""
        try:
            run = self.sync_client.actor(actor_id).call(run_input=run_input)
            print(f"▶️ Actor run started with ID: {run['id']}")
            
            async with self.async_client.websocket() as ws_client:
                print("👂 Listening for events... (Stops automatically when run finishes)")
                async for event in ws_client:
                    if event.get('resource', {}).get('id') == run['id']:
                        event_name = event.get('eventName', 'UNKNOWN').split('.')[-1].upper()
                        print(f"  - Event Received: RUN {event_name}")
                        if event_name in ['SUCCEEDED', 'FAILED', 'TIMED_OUT', 'ABORTED']:
                            print("🏁 Run finished. Closing websocket.")
                            break
            
            return {"status": "success", "run_id": run['id']}
        except Exception as e:
            print(f"❌ An error occurred while listening to events: {e}")
            return {"status": "error", "message": str(e)}

    def create_webhook(self, actor_id: str, event_types: list, request_url: str):
        """
        Creates a webhook for a specific actor.
        """
        print(f"🔗 Creating webhook for actor: {actor_id}")
        try:
            webhook_template = {
                "is_enabled": True,
                "event_types": event_types,
                "condition": { "actorId": actor_id },
                "request_url": request_url,
            }
            new_webhook = self.sync_client.webhooks().create(webhook_template)
            print(f"✅ Webhook created successfully with ID: {new_webhook['id']}")
            return {"status": "success", "webhook_id": new_webhook['id']}
        except Exception as e:
            print(f"❌ An error occurred while creating the webhook: {e}")
            return {"status": "error", "message": str(e)}


