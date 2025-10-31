import os
import sys
import types
import runpy
from pathlib import Path


def _make_fake_wrapper():
    class FakeWrapper:
        def __init__(self, token=None):
            self.token = token

        def run_actor_and_get_results(self, actor_id, run_input, output_format='json', results_dir='results'):
            return {"status": "success", "item_count": 2, "file": None, "run_id": "run_abc"}

        def get_last_run_results(self, actor_id, status='SUCCEEDED', output_format='json', results_dir='results'):
            return {"status": "success", "item_count": 1, "file": None, "run_id": "run_last"}

        def listen_to_run_events(self, actor_id, run_input):
            return {"status": "success", "run_id": "run_listen"}

        def create_webhook(self, actor_id, event_types, request_url):
            return {"status": "success", "webhook_id": "wh_123"}

    mod = types.ModuleType('apify_wrapper')
    mod.ApifyClientWrapper = FakeWrapper
    return mod


def _run_script_with_args(script_path: str, argv: list):
    """Run a Python script (path) as __main__ with given argv and return captured stdout/stderr."""
    old_argv = sys.argv.copy()
    old_modules = sys.modules.copy()
    try:
        # Inject fake apify_wrapper before executing the script so imports use it
        sys.modules['apify_wrapper'] = _make_fake_wrapper()
        os.environ['APIFY_TOKEN'] = 'fake-token'

        sys.argv = argv
        # runpy.run_path executes the script as __main__
        runpy.run_path(script_path, run_name='__main__')
    finally:
        sys.argv = old_argv
        # restore modules (remove our injected module)
        for k in list(sys.modules.keys()):
            if k not in old_modules:
                del sys.modules[k]
        os.environ.pop('APIFY_TOKEN', None)


def test_run_cli_flow(capsys):
    script = Path(__file__).resolve().parents[1] / 'run.py'
    args = ['run.py', 'run', '--actor_id', 'example/actor', '--input_json', 'tests/inputs/job_scraper_hMvNSpz.json']
    _run_script_with_args(str(script), args)
    out, err = capsys.readouterr()
    assert 'status' in out or 'Results' in out


def test_get_last_run_cli_flow(capsys):
    script = Path(__file__).resolve().parents[1] / 'run.py'
    args = ['run.py', 'get-last-run', 'example/actor']
    _run_script_with_args(str(script), args)
    out, err = capsys.readouterr()
    assert 'status' in out or 'Results' in out


def test_listen_and_webhook_flows(capsys):
    script = Path(__file__).resolve().parents[1] / 'run.py'

    # listen
    args_listen = ['run.py', 'listen', 'example/actor', 'tests/inputs/job_scraper_hMvNSpz.json']
    _run_script_with_args(str(script), args_listen)
    out, err = capsys.readouterr()
    assert 'status' in out or 'Results' in out

    # create-webhook
    args_wh = ['run.py', 'create-webhook', 'example/actor', '--url', 'https://example.com/webhook', '--events', 'ACTOR.RUN.SUCCEEDED']
    _run_script_with_args(str(script), args_wh)
    out, err = capsys.readouterr()
    assert 'webhook_id' in out or 'status' in out
