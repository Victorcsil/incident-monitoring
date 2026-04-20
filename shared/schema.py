from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class SourceSystem(str, Enum):
    DATABRICKS = "databricks"
    DBT = "dbt"


class FactIncident(BaseModel):
    # Identity
    incident_id: str          # you will generate this as a hash
    occurred_at: datetime
    ingested_at: datetime
    is_synthetic: bool = False

    # Source
    source_system: SourceSystem
    source_run_id: str
    job_id: str | None = None
    task_id: str | None = None
    dbt_invocation_id: str | None = None  # only for dbt runs

    # Error — from runs/get-output
    error_class: str           # termination_details.code e.g. RUN_EXECUTION_ERROR
    error_message: str         # error field from get-output
    stack_trace: str | None = None  # error_trace stripped of ANSI codes
    stack_trace_hash: str | None = None  # SHA256 of stack_trace for dedup

    # Lineage — only populated for dbt runs
    upstream_dbt_nodes: list[str] = Field(default_factory=list)
    downstream_dbt_nodes: list[str] = Field(default_factory=list)
    failing_dbt_node: str | None = None

    # Label — filled in manually or by the generator
    root_cause_label: str | None = None
    resolution_notes: str | None = None
