# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **dbt + Python** project for incident monitoring — it ingests failure data from Databricks Jobs API and dbt artifacts, validates it against a shared Pydantic schema, and consolidates it into a `fact_incidents` table on Databricks.

## Commands

All dbt commands run from the `incident_monitoring/` directory:

```bash
cd incident_monitoring
dbt run          # execute models
dbt test         # run schema tests
dbt compile      # compile SQL without executing
dbt clean        # remove target/ and dbt_packages/
dbt docs generate
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Architecture

The project has two top-level components:

### `shared/` — Python schema library
- `schema.py` — Pydantic `FactIncident` model (the canonical data contract) and `SourceSystem` enum (`databricks` | `dbt`)
- `schema_contract.md` — Field-by-field documentation for all 18 fields across five categories: Identity, Source, Error, Lineage, Label

### `incident_monitoring/` — dbt project
- Profile: `incident_monitoring`, adapter: `dbt-databricks`
- Models live in `models/`; currently contains example placeholder models
- `target/manifest.json` and `target/run_results.json` are consumed by the dbt incident extractor

### Data flow

```
Databricks Jobs API        dbt artifacts
  (runs/get-output)     (manifest + run_results)
         |                       |
         +-------> FactIncident <-+
                  (schema.py)
                       |
                  fact_incidents
                  (Databricks table)
```

- **Deduplication**: `incident_id` is a SHA-256 hash of `(source_system, source_run_id, task_id)` — ensures idempotent loads.
- **Root cause labels**: 10 structured labels defined in `schema_contract.md` (e.g., `spark_oom_or_executor_lost`, `dbt_test_not_null_failure`).

## Key Design Notes

- The `shared/` schema is the single source of truth for what constitutes an incident. Any new fields must be added there first, then populated in each extractor.
- The example models in `models/example/` are starter scaffolding; `my_first_dbt_model.sql` intentionally includes a null `id` row to demonstrate failing tests.
- The dbt profile (`~/.dbt/profiles.yml`) must be configured locally with valid Databricks connection credentials — it is not stored in this repo.
