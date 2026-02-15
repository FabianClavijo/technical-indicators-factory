from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentSpec:
    name: str
    goal: str


def build_agents() -> dict[str, AgentSpec]:
    return {
        "orchestrator": AgentSpec("OrchestratorAgent", "Run deterministic end-to-end pipeline"),
        "paper_to_spec": AgentSpec("PaperToSpecAgent", "Normalize indicator catalog with priority tiers"),
        "data_contract": AgentSpec("DataContractAgent", "Validate upstream refs and choose price field"),
        "indicator_engineer": AgentSpec("IndicatorEngineerAgent", "Compute indicators without look-ahead"),
        "qa": AgentSpec("QAAgent", "Run QA and leakage checks"),
        "release": AgentSpec("ReleaseAgent", "Persist dataset, metadata, reports, and summary"),
    }
