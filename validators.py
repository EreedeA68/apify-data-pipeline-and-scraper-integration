import json
import os
from typing import Tuple, Dict, Set, List

def detect_input_shape(payload: Dict) -> str:
    """Return 'params' if payload looks like params-style (contains actor_id),
    'run_input' if it looks like a run_input-only payload, or raise ValueError.
    """
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object / dict")

    if 'actor_id' in payload or 'actorId' in payload:
        return 'params'

    # Load run_input signals from config if available, else use the built-in defaults.
    run_input_signals: Set[str] = set()
    config_path = os.path.join(os.path.dirname(__file__), 'tests', 'validator_signals.json')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
                run_input_signals = set(cfg.get('run_input_signals', []))
        except Exception:
            # Fall back to defaults if config is malformed
            run_input_signals = set()

    if not run_input_signals:
        # Built-in default set
        run_input_signals = {
            'keywords', 'location', 'maxItems', 'limit', 'max_result', 'position',
            'directUrls', 'startUrls', 'hashtags', 'searchStringsArray', 'queries',
            'postIds', 'usernames', 'resultsLimit', 'resultsPerPage', 'resultsType',
            'searchLimit', 'locationQuery', 'includeWebResults', 'country', 'count',
            'urls', 'captionText', 'maxRows', 'query', 'followApplyRedirects',
            'parseCompanyDetails', 'saveOnlyUniqueItems', 'business_type', 'opening_date'
        }
    if any(k in payload for k in run_input_signals):
        return 'run_input'

    # Fallback: consider it a run_input if it has many keys (helps with unusual shapes)
    if len(payload.keys()) >= 2:
        return 'run_input'

    raise ValueError('Unable to detect payload shape. Provide either params-style (with actor_id) or a run_input payload.')

def validate_required_fields_for_run_input(run_input: Dict) -> Tuple[bool, str]:
    """Lightweight validation for run_input payloads used in tests.
    Returns (ok, message). This is intentionally permissive — it's a quick fail-fast check.
    """
    if not isinstance(run_input, dict):
        return False, 'run_input must be a JSON object.'

    # Load required signals from config if available, else use built-in defaults.
    config_path = os.path.join(os.path.dirname(__file__), 'tests', 'validator_signals.json')
    required_signals: List[str] = []
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
                required_signals = cfg.get('required_signals', [])
        except Exception:
            required_signals = []

    if not required_signals:
        required_signals = [
            'keywords', 'location', 'maxItems', 'limit', 'max_result', 'position',
            'directUrls', 'startUrls', 'hashtags', 'searchStringsArray', 'queries',
            'postIds', 'usernames', 'resultsLimit', 'resultsPerPage', 'query', 'urls',
            'count', 'maxRows', 'business_type', 'opening_date'
        ]
    if any(field in run_input for field in required_signals):
        return True, 'ok'

    # Accept more complex run_input shapes (like the lead search) if they have specific keys
    lead_signals = ['company_locations', 'contact_levels', 'email_status']
    if any(field in run_input for field in lead_signals):
        return True, 'ok'

    return False, 'run_input is missing known required signals (keywords/location/limit/etc)'
import json
import os
from typing import Tuple, Dict, Set, List

def detect_input_shape(payload: Dict) -> str:
    """Return 'params' if payload looks like params-style (contains actor_id),
    'run_input' if it looks like a run_input-only payload, or raise ValueError.
    """
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object / dict")

    if 'actor_id' in payload or 'actorId' in payload:
        return 'params'

    # Load run_input signals from config if available, else use the built-in defaults.
    run_input_signals: Set[str] = set()
    config_path = os.path.join(os.path.dirname(__file__), 'tests', 'validator_signals.json')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
                run_input_signals = set(cfg.get('run_input_signals', []))
        except Exception:
            # Fall back to defaults if config is malformed
            run_input_signals = set()

    if not run_input_signals:
        # Built-in default set
        run_input_signals = {
            'keywords', 'location', 'maxItems', 'limit', 'max_result', 'position',
            'directUrls', 'startUrls', 'hashtags', 'searchStringsArray', 'queries',
            'postIds', 'usernames', 'resultsLimit', 'resultsPerPage', 'resultsType',
            'searchLimit', 'locationQuery', 'includeWebResults', 'country', 'count',
            'urls', 'captionText', 'maxRows', 'query', 'followApplyRedirects',
            'parseCompanyDetails', 'saveOnlyUniqueItems', 'business_type', 'opening_date'
        }
    if any(k in payload for k in run_input_signals):
        return 'run_input'

    # Fallback: consider it a run_input if it has many keys (helps with unusual shapes)
    if len(payload.keys()) >= 2:
        return 'run_input'

    raise ValueError('Unable to detect payload shape. Provide either params-style (with actor_id) or a run_input payload.')

def validate_required_fields_for_run_input(run_input: Dict) -> Tuple[bool, str]:
    """Lightweight validation for run_input payloads used in tests.
    Returns (ok, message). This is intentionally permissive — it's a quick fail-fast check.
    """
    if not isinstance(run_input, dict):
        return False, 'run_input must be a JSON object.'

    # Load required signals from config if available, else use built-in defaults.
    config_path = os.path.join(os.path.dirname(__file__), 'tests', 'validator_signals.json')
    required_signals: List[str] = []
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
                required_signals = cfg.get('required_signals', [])
        except Exception:
            required_signals = []

    if not required_signals:
        required_signals = [
            'keywords', 'location', 'maxItems', 'limit', 'max_result', 'position',
            'directUrls', 'startUrls', 'hashtags', 'searchStringsArray', 'queries',
            'postIds', 'usernames', 'resultsLimit', 'resultsPerPage', 'query', 'urls',
            'count', 'maxRows', 'business_type', 'opening_date'
        ]
    if any(field in run_input for field in required_signals):
        return True, 'ok'

    # Accept more complex run_input shapes (like the lead search) if they have specific keys
    lead_signals = ['company_locations', 'contact_levels', 'email_status']
    if any(field in run_input for field in lead_signals):
        return True, 'ok'

    return False, 'run_input is missing known required signals (keywords/location/limit/etc).'
