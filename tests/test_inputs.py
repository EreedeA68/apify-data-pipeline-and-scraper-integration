import json
from pathlib import Path
import os
import sys
import pytest

# ensure repo root is on sys.path so tests can import top-level modules like apify_wrapper
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Insert a small stub module named 'apify_client' to avoid import collisions with
# the local `apify_client.py` file which would otherwise shadow the external
# 'apify-client' package. this stub provides a no-op apifyclient class so the
# top-level imports in the wrapper succeed during test collection. the tests
# later monkeypatch apify_wrapper.ApifyClient with a fully-featured fake.
import types
if 'apify_client' not in sys.modules:
    stub = types.ModuleType('apify_client')
    class _StubApifyClient:
        def __init__(self, token=None, api_url=None):
            pass
    stub.ApifyClient = _StubApifyClient
    sys.modules['apify_client'] = stub

import apify_wrapper
from validators import detect_input_shape, validate_required_fields_for_run_input


class FakeActor:
    def __init__(self, actor_id, last_run_id='run_123', dataset_id='dataset_123'):
        self.actor_id = actor_id
        self._last_run = {'id': last_run_id, 'defaultDatasetId': dataset_id}
        self.last_call_args = None

    def call(self, run_input=None):
        # record the last call for assertions
        self.last_call_args = {'run_input': run_input}
        return self._last_run


class FakeDataset:
    def __init__(self, items):
        self._items = items

    def iterate_items(self):
        return list(self._items)


class FakeApifyClient:
    # Simple fake that provides actor() and dataset()
    def __init__(self, token=None, api_url=None):
        self._last_actor = None
        self._dataset_items = [{'id': 1, 'title': 'item1'}, {'id': 2, 'title': 'item2'}]

    def actor(self, actor_id):
        self._last_actor = FakeActor(actor_id)
        return self._last_actor

    def dataset(self, dataset_id):
        return FakeDataset(self._dataset_items)


@pytest.mark.parametrize('input_file', [
    'tests/inputs/lead_search_heLL6.json',
    'tests/inputs/job_scraper_hMvNSpz.json',
    'tests/inputs/job_scraper_KE649.json',
])
def test_wrapper_calls_actor_and_fetches_dataset(monkeypatch, input_file):
    # Load input
    p = Path(input_file)
    assert p.exists(), f"Input {input_file} must exist for tests"
    payload = json.loads(p.read_text())

    # Detect shape
    shape = detect_input_shape(payload)
    assert shape in ('run_input', 'params')

    run_input = payload if shape == 'run_input' else payload.get('run_input', {})
    ok, msg = validate_required_fields_for_run_input(run_input)
    assert ok, f"Validation failed: {msg}"

    # Patch the ApifyClient used by apify_wrapper to our fake
    monkeypatch.setattr(apify_wrapper, 'ApifyClient', FakeApifyClient)

    # Create wrapper and run
    wrapper = apify_wrapper.ApifyClientWrapper(token='fake-token')
    actor_id = 'test/test-actor'
    result = wrapper.run_actor_and_get_results(actor_id, run_input)

    # Basic assertions
    assert result['status'] == 'success'
    assert result['item_count'] == 2

    # Ensure the fake actor recorded the run_input passed
    fake_actor = wrapper.sync_client._last_actor
    assert fake_actor is not None
    assert fake_actor.last_call_args['run_input'] == run_input
