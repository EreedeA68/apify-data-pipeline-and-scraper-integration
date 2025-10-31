"""
local_apify_client.py

This file contains a local wrapper that was previously named `apify_client.py`.
It has been renamed to avoid shadowing the installed `apify_client` package
from PyPI which exports `ApifyClient`. Import the package as `apify_client`.

If you intentionally want to use this local wrapper instead of the official
package, import `local_apify_client.ApifyClientWrapper` explicitly.
"""
import os
import json
import csv
import asyncio
from apify_client import ApifyClient

class ApifyClientWrapper:
    """
    Local copy of the Apify client wrapper. Kept for backwards-compatibility
    and local edits. Prefer importing the canonical wrapper `apify_wrapper.ApifyClientWrapper`.
    """
    def __init__(self, token: str):
        if not token:
            raise ValueError("Apify API token is required.")
        self.sync_client = ApifyClient(token)
        self.async_client = ApifyClient(token, api_url=self.sync_client.api_url)

    def _save_results(self, dataset_items: list, base_filename: str, output_format: str = 'json', results_dir: str = 'results'):
        if not dataset_items:
            print("∅ No items to save.")
            return None

        if not os.path.exists(results_dir):
            os.makedirs(results_dir)
        filepath = os.path.join(results_dir, f"{base_filename}.{output_format}")

        if output_format == 'csv':
            headers = set()
            for item in dataset_items:
                headers.update(item.keys())
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=sorted(list(headers)))
                writer.writeheader()
                for item in dataset_items:
                    for key, value in item.items():
                        if isinstance(value, (dict, list)):
                            item[key] = json.dumps(value)
                    writer.writerow(item)
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(dataset_items, f, indent=4)

        print(f"💾 Results saved to '{filepath}'")
        return filepath

    def run_actor_and_get_results(self, actor_id: str, run_input: dict, output_format: str = 'json', results_dir: str = 'results'):
        print(f"🚀 Starting actor: {actor_id}")
        try:
            run = self.sync_client.actor(actor_id).call(run_input=run_input)
            dataset_items = list(self.sync_client.dataset(run['defaultDatasetId']).iterate_items())
            safe_actor_name = actor_id.replace('/', '_')
            base_filename = f"{safe_actor_name}_results_{run['id']}"
            filepath = self._save_results(dataset_items, base_filename, output_format, results_dir)
            return {"status": "success", "item_count": len(dataset_items), "file": filepath, "run_id": run['id']}
        except Exception as e:
            print(f"❌ An error occurred during actor run: {e}")
            return {"status": "error", "message": str(e)}
