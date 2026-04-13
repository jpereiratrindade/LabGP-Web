from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class ResearchProjectDTO:
    title: str
    summary: str
    coordinator: str
    institution: str
    program: str
    thematic_axis: str
    call_notice: str
    project_type: str
    line: str
    source_repo_path: str
    lifecycle_status: str
    board_status: str
    software_intensive: bool
    start_date: date | None
    end_date: date | None
    duration_months: int
    planned_deliverables: int
    delivered_deliverables: int
    review_meetings: int
    has_methodology: bool
    has_work_plan: bool
    has_timeline: bool
    has_budget_plan: bool
    has_territorial_network: bool
    has_data_governance: bool
    has_validation_plan: bool
    has_public_policy_alignment: bool
    has_readme: bool
    has_ci: bool
    has_tests: bool
    tags: list[str]
    problem_statement: str
    justification: str
    general_objective: str
    specific_objectives: str
    methodology: str
    work_plan_summary: str
    expected_deliverables_summary: str


@dataclass(frozen=True)
class RoundRecordDTO:
    identifier: str
    title: str
    status: str
    intent: str
    next_gate: str
    spec_packet_path: str
    execution_plan_path: str
    evidence_path: str
    feedback_path: str


@dataclass(frozen=True)
class AdrRecordDTO:
    identifier: str
    title: str
    context: str
    decision: str
    consequences: str


@dataclass(frozen=True)
class DaiEntryDTO:
    kind: str
    title: str
    owner: str
    notes: str
    due_at: date | None
    closed: bool


@dataclass(frozen=True)
class GovernanceProfileDTO:
    analyzed_path: str
    path_available: bool
    has_adr: bool
    has_ddd: bool
    has_dai: bool
    has_policies: bool
    has_tool_contracts: bool
    has_approval_matrix: bool
    has_audit_evidence: bool
    governance_signals: int
    maturity_score: int
    institutional_score: int
    researcher_score: int
    vibe_risk: int
    maturity_label: str
    next_actions: list[str]
