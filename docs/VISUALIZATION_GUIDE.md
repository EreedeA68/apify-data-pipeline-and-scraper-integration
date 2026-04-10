# Visualization Guide for Client Demos

Use these files to present the project to future clients:

- docs/CLIENT_OVERVIEW.html
- docs/CLIENT_DATA_FLOW.html
- docs/CLIENT_DATA_CLEANING.html
- docs/CLIENT_INPUT_SPEC.html
- docs/PROJECT_OVERVIEW.md
- docs/CLIENT_ONBOARDING.md
- docs/CLIENT_PROFILES.md
- docs/SECURITY_AND_PRIVACY.md
- docs/samples/

## Quick demo flow (5 minutes)

1. Open docs/CLIENT_OVERVIEW.html in a browser.
2. Open docs/CLIENT_DATA_FLOW.html for lifecycle explanation.
3. Open docs/CLIENT_DATA_CLEANING.html to show quality controls.
4. Open docs/CLIENT_INPUT_SPEC.html to show payload expectations.
5. Open docs/PROJECT_OVERVIEW.md to show architecture and lifecycle.
6. Open docs/CLIENT_ONBOARDING.md when discussing process and timeline.
7. Open docs/samples/ to preview expected output format and quality.

## Talking points

- Every client request maps to a stable job key in jobs.json.
- Inputs are versioned templates under inputs/.
- Runs are reproducible through run.py and tools/cli.py.
- Outputs are auditable through results plus manifest and logs.

## One-command profile execution

For non-technical operators, run client bundles with:

```powershell
python tools/run_client_bundle.py --profile lead_gen --dry-run
```

Available profiles:

- lead_gen
- hiring_intel
- social_discovery
- local_research

## Optional add-ons

- Add a weekly snapshot of run success rates.
- Add a client-specific filtered matrix for only their actors.
- Add a screenshot section with before/after run examples.
