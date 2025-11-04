import os
import sys
import types
import pytest

# ensure repo root is on sys.path so we can import apify_wrapper
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# insert a small stub apify_client module to avoid importing the local apify_client.py
# which would otherwise shadow the external package and cause circular import errors.
if 'apify_client' not in sys.modules:
    stub = types.ModuleType('apify_client')
    class _StubApifyClient:
        def __init__(self, token=None, api_url=None):
            pass
    stub.ApifyClient = _StubApifyClient
    sys.modules['apify_client'] = stub

import apify_wrapper
import json
from pathlib import Path


class FakeActor:
    def __init__(self, actor_id, run_id='run_123', dataset_id='dataset_123'):
        self.actor_id = actor_id
        self._run = {'id': run_id, 'defaultDatasetId': dataset_id}
        self.last_call_args = None

    def call(self, run_input=None):
        self.last_call_args = {'run_input': run_input}
        return self._run


class FakeDataset:
    def __init__(self, items=None):
        self._items = items or []

    def iterate_items(self):
        return list(self._items)


class FakeApifyClient:
    """A small fake ApifyClient used by tests.

    Tests can access `wrapper.sync_client` after creating an
    `ApifyClientWrapper` and mutate `_dataset_items` or
    `_last_run` on the stored actor to control behavior.
    """
    def __init__(self, token=None, api_url=None):
        self._last_actor = None
        # default dataset items returned by dataset().iterate_items()
        self._dataset_items = []

    def actor(self, actor_id):
        # always create a new fakeactor for simplicity
        self._last_actor = FakeActor(actor_id)
        return self._last_actor

    def dataset(self, dataset_id):
        return FakeDataset(self._dataset_items)


@pytest.fixture(autouse=False)
def mock_apify_client(monkeypatch):
    """Fixture that patches apify_wrapper.ApifyClient with our FakeApifyClient.

    Usage in tests:
      - Accept `mock_apify_client` in test signature to enable the fake client.
      - Create `wrapper = apify_wrapper.ApifyClientWrapper(token='fake')`.
      - Configure `wrapper.sync_client._dataset_items = [...]` and/or
        `wrapper.sync_client._last_actor._run = {...}` before calling wrapper methods.
    """
    monkeypatch.setattr(apify_wrapper, 'ApifyClient', FakeApifyClient)
    yield FakeApifyClient


@pytest.fixture(scope='session', autouse=True)
def ensure_inputs_from_bundle():
    """Ensure per-input JSON files exist for tests by extracting them from the
    canonical inputs bundle (if present). Any files created by this fixture
    are removed after the test session.
    """
    created = []
    bundle_paths = [Path('tests/inputs/inputs_bundle.json'), Path('tests/inputs_bundle.json')]
    bundle = None
    for p in bundle_paths:
        if p.exists():
            try:
                bundle = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                bundle = None
            break

    if bundle:
        inputs_dir = Path('tests/inputs')
        inputs_dir.mkdir(parents=True, exist_ok=True)
        for key, payload in bundle.items():
            target = inputs_dir / f"{key}.json"
            if not target.exists():
                try:
                    target.write_text(json.dumps(payload, indent=2), encoding='utf-8')
                    created.append(target)
                except Exception:
                    # ignore write errors; tests will fail later if important
                    pass

    yield

    # cleanup any files we created
    for p in created:
        try:
            if p.exists():
                p.unlink()
        except Exception:
            pass
