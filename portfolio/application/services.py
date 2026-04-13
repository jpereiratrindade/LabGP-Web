from django.utils import timezone

from portfolio.application.dtos import (
    AdrRecordDTO,
    DaiEntryDTO,
    GovernanceProfileDTO,
    ResearchProjectDTO,
    RoundRecordDTO,
)
from portfolio.models import AdrRecord, DaiEntry, ProjectGovernanceProfile, ResearchProject, RoundRecord


def save_research_project(
    dto: ResearchProjectDTO,
    instance: ResearchProject | None = None,
    responsible_user=None,
) -> ResearchProject:
    project = instance or ResearchProject()
    project.title = dto.title
    project.summary = dto.summary
    project.coordinator = dto.coordinator
    project.institution = dto.institution
    project.program = dto.program
    project.thematic_axis = dto.thematic_axis
    project.call_notice = dto.call_notice
    project.project_type = dto.project_type
    project.line = dto.line
    project.source_repo_path = dto.source_repo_path
    project.lifecycle_status = dto.lifecycle_status
    project.board_status = dto.board_status
    project.software_intensive = dto.software_intensive
    project.start_date = dto.start_date
    project.end_date = dto.end_date
    project.duration_months = dto.duration_months
    project.planned_deliverables = dto.planned_deliverables
    project.delivered_deliverables = dto.delivered_deliverables
    project.review_meetings = dto.review_meetings
    project.has_methodology = dto.has_methodology
    project.has_work_plan = dto.has_work_plan
    project.has_timeline = dto.has_timeline
    project.has_budget_plan = dto.has_budget_plan
    project.has_territorial_network = dto.has_territorial_network
    project.has_data_governance = dto.has_data_governance
    project.has_validation_plan = dto.has_validation_plan
    project.has_public_policy_alignment = dto.has_public_policy_alignment
    project.has_readme = dto.has_readme
    project.has_ci = dto.has_ci
    project.has_tests = dto.has_tests
    project.tags = dto.tags
    project.problem_statement = dto.problem_statement
    project.justification = dto.justification
    project.general_objective = dto.general_objective
    project.specific_objectives = dto.specific_objectives
    project.methodology = dto.methodology
    project.work_plan_summary = dto.work_plan_summary
    project.expected_deliverables_summary = dto.expected_deliverables_summary
    if responsible_user and not project.responsible_user_id:
        project.responsible_user = responsible_user
    project.save()
    return project


def save_round_record(
    project: ResearchProject,
    dto: RoundRecordDTO,
    instance: RoundRecord | None = None,
) -> RoundRecord:
    round_record = instance or RoundRecord(project=project)
    round_record.project = project
    round_record.identifier = dto.identifier
    round_record.title = dto.title
    round_record.status = dto.status
    round_record.intent = dto.intent
    round_record.next_gate = dto.next_gate
    round_record.spec_packet_path = dto.spec_packet_path
    round_record.execution_plan_path = dto.execution_plan_path
    round_record.evidence_path = dto.evidence_path
    round_record.feedback_path = dto.feedback_path
    round_record.save()
    return round_record


def save_adr_record(
    project: ResearchProject,
    dto: AdrRecordDTO,
    instance: AdrRecord | None = None,
) -> AdrRecord:
    adr_record = instance or AdrRecord(project=project)
    adr_record.project = project
    adr_record.identifier = dto.identifier
    adr_record.title = dto.title
    adr_record.context = dto.context
    adr_record.decision = dto.decision
    adr_record.consequences = dto.consequences
    adr_record.save()
    return adr_record


def save_dai_entry(
    project: ResearchProject,
    dto: DaiEntryDTO,
    instance: DaiEntry | None = None,
) -> DaiEntry:
    dai_entry = instance or DaiEntry(project=project)
    dai_entry.project = project
    dai_entry.kind = dto.kind
    dai_entry.title = dto.title
    dai_entry.owner = dto.owner
    dai_entry.notes = dto.notes
    dai_entry.due_at = dto.due_at
    dai_entry.closed = dto.closed
    if dai_entry.closed and not dai_entry.closed_at:
        dai_entry.closed_at = timezone.now()
    if not dai_entry.closed:
        dai_entry.closed_at = None
    dai_entry.save()
    return dai_entry


def save_governance_profile(
    project: ResearchProject,
    dto: GovernanceProfileDTO,
    instance: ProjectGovernanceProfile | None = None,
) -> ProjectGovernanceProfile:
    profile = instance or ProjectGovernanceProfile(project=project)
    profile.project = project
    profile.analyzed_path = dto.analyzed_path
    profile.path_available = dto.path_available
    profile.has_adr = dto.has_adr
    profile.has_ddd = dto.has_ddd
    profile.has_dai = dto.has_dai
    profile.has_policies = dto.has_policies
    profile.has_tool_contracts = dto.has_tool_contracts
    profile.has_approval_matrix = dto.has_approval_matrix
    profile.has_audit_evidence = dto.has_audit_evidence
    profile.governance_signals = dto.governance_signals
    profile.maturity_score = dto.maturity_score
    profile.institutional_score = dto.institutional_score
    profile.researcher_score = dto.researcher_score
    profile.vibe_risk = dto.vibe_risk
    profile.maturity_label = dto.maturity_label
    profile.next_actions = dto.next_actions
    if not profile.analyzed_at:
        profile.analyzed_at = timezone.now()
    profile.save()
    return profile
