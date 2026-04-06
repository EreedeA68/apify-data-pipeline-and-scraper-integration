# Visualization Guide for Client Demos

Use these files to present the project to future clients:

- docs/CLIENT_OVERVIEW.html
- docs/PROJECT_OVERVIEW.md

## Quick demo flow (5 minutes)

1. Open docs/CLIENT_OVERVIEW.html in a browser.
2. Explain the top metrics cards.
3. Walk through the pipeline flow row.
4. Scroll the coverage matrix and show actor/job coverage.
5. Open docs/PROJECT_OVERVIEW.md to show architecture and lifecycle.

## Talking points

- Every client request maps to a stable job key in jobs.json.
- Inputs are versioned templates under inputs/.
- Runs are reproducible through run.py and tools/cli.py.
- Outputs are auditable through results plus manifest and logs.

## Optional add-ons

- Add a weekly snapshot of run success rates.
- Add a client-specific filtered matrix for only their actors.
- Add a screenshot section with before/after run examples.
