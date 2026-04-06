# Apify Data Pipeline Overview

This document is designed for non-technical clients and stakeholders.

## What this project does

The pipeline runs selected Apify actors from a curated job registry, using controlled input templates, then stores auditable outputs for reporting and follow-up work.

## System architecture

```mermaid
flowchart LR
    A[Client Request] --> B[Choose Job in jobs.json]
    B --> C[Load Input Template from inputs]
    C --> D[run.py or tools/cli.py]
    D --> E[Apify Actor API]
    E --> F[Dataset Items]
    F --> G[Save Result JSON or JSONL]
    G --> H[Write Manifest and Logs]
    H --> I[Client Delivery and QA]
```

## Execution lifecycle

1. A job key is selected from jobs.json.
2. The mapped actor_id and params_file are resolved.
3. The runner validates and launches the actor.
4. Results are streamed and saved in results/.
5. A manifest is written for traceability.
6. Outputs are reviewed and shared with the client.

## Data contract (high level)

- Input source: inputs/<actor-folder>/example-N.json
- Job registry: jobs.json
- Output location: results/
- Operational logs: logs/

## Why this structure is client friendly

- Repeatable: same job key can be rerun with controlled inputs.
- Auditable: each run has saved output and manifest context.
- Scalable: new actors can be added with the same workflow.
