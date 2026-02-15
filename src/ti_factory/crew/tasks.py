from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TaskSpec:
    name: str
    owner: str
    output: str


def build_tasks() -> list[TaskSpec]:
    return [
        TaskSpec("Load upstream metadata + QA context", "orchestrator", "upstream context"),
        TaskSpec("Validate contracts + choose fields", "data_contract", "contract report"),
        TaskSpec("Build indicator spec", "paper_to_spec", "normalized catalog"),
        TaskSpec("Compute indicators", "indicator_engineer", "feature dataframe"),
        TaskSpec("Run QA", "qa", "qa reports"),
        TaskSpec("Persist outputs", "release", "dataset paths + run summary"),
    ]
