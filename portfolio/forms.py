from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

from portfolio.application.dtos import (
    AdrRecordDTO,
    DaiEntryDTO,
    GovernanceProfileDTO,
    ResearchProjectDTO,
    RoundRecordDTO,
)
from .models import (
    AdrRecord,
    DaiEntry,
    ProjectGovernanceProfile,
    ProjectMembership,
    ResearchProject,
    RoundRecord,
)


class DateInput(forms.DateInput):
    input_type = "date"


class PtBrAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label="Usuario")
    password = forms.CharField(label="Senha", strip=False, widget=forms.PasswordInput)


class ResearchProjectForm(forms.ModelForm):
    tags_text = forms.CharField(
        required=False,
        label="Tags institucionais",
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Uma tag por linha para facilitar leitura e busca institucional.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["tags_text"].initial = "\n".join(self.instance.tags)

    def clean_tags_text(self):
        raw_value = self.cleaned_data.get("tags_text", "")
        return [line.strip() for line in raw_value.splitlines() if line.strip()]

    def to_dto(self) -> ResearchProjectDTO:
        cleaned_data = self.cleaned_data.copy()
        cleaned_data["tags"] = cleaned_data.pop("tags_text", [])
        return ResearchProjectDTO(**cleaned_data)

    class Meta:
        model = ResearchProject
        fields = [
            "title",
            "summary",
            "coordinator",
            "institution",
            "program",
            "thematic_axis",
            "call_notice",
            "project_type",
            "line",
            "source_repo_path",
            "lifecycle_status",
            "board_status",
            "software_intensive",
            "start_date",
            "end_date",
            "duration_months",
            "planned_deliverables",
            "delivered_deliverables",
            "review_meetings",
            "has_methodology",
            "has_work_plan",
            "has_timeline",
            "has_budget_plan",
            "has_territorial_network",
            "has_data_governance",
            "has_validation_plan",
            "has_public_policy_alignment",
            "has_readme",
            "has_ci",
            "has_tests",
            "problem_statement",
            "justification",
            "general_objective",
            "specific_objectives",
            "methodology",
            "work_plan_summary",
            "expected_deliverables_summary",
        ]
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 4}),
            "problem_statement": forms.Textarea(attrs={"rows": 4}),
            "justification": forms.Textarea(attrs={"rows": 4}),
            "general_objective": forms.Textarea(attrs={"rows": 4}),
            "specific_objectives": forms.Textarea(attrs={"rows": 4}),
            "methodology": forms.Textarea(attrs={"rows": 5}),
            "work_plan_summary": forms.Textarea(attrs={"rows": 4}),
            "expected_deliverables_summary": forms.Textarea(attrs={"rows": 4}),
            "start_date": DateInput(),
            "end_date": DateInput(),
        }
        labels = {
            "title": "Titulo do projeto",
            "summary": "Resumo",
            "coordinator": "Coordenacao",
            "institution": "Instituicao",
            "program": "Programa",
            "thematic_axis": "Eixo tematico",
            "call_notice": "Edital",
            "project_type": "Tipo de projeto",
            "line": "Linha",
            "source_repo_path": "Caminho do repositorio fonte",
            "lifecycle_status": "Fase do projeto",
            "board_status": "Status no quadro",
            "software_intensive": "Projeto intensivo em software",
            "start_date": "Data de inicio",
            "end_date": "Data de termino",
            "duration_months": "Duracao em meses",
            "planned_deliverables": "Entregas planejadas",
            "delivered_deliverables": "Entregas realizadas",
            "review_meetings": "Reunioes de revisao",
            "has_methodology": "Possui metodologia",
            "has_work_plan": "Possui plano de trabalho",
            "has_timeline": "Possui cronograma",
            "has_budget_plan": "Possui plano orcamentario",
            "has_territorial_network": "Possui rede territorial",
            "has_data_governance": "Possui governanca de dados",
            "has_validation_plan": "Possui plano de validacao",
            "has_public_policy_alignment": "Possui alinhamento com politicas publicas",
            "has_readme": "Possui README",
            "has_ci": "Possui CI",
            "has_tests": "Possui testes",
            "problem_statement": "Problema",
            "justification": "Justificativa",
            "general_objective": "Objetivo geral",
            "specific_objectives": "Objetivos especificos",
            "methodology": "Metodologia",
            "work_plan_summary": "Resumo do plano de trabalho",
            "expected_deliverables_summary": "Resumo das entregas esperadas",
        }


class ProjectScopedModelForm(forms.ModelForm):
    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project or getattr(self.instance, "project", None)
        if self.project and hasattr(self.instance, "project_id") and not self.instance.project_id:
            self.instance.project = self.project


class RoundRecordForm(forms.ModelForm):
    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project or getattr(self.instance, "project", None)
        if self.project and not self.instance.project_id:
            self.instance.project = self.project

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get("identifier")
        project = self.project or getattr(self.instance, "project", None)

        if identifier and project:
            duplicate_round = RoundRecord.objects.filter(
                project=project,
                identifier=identifier,
            )
            if self.instance.pk:
                duplicate_round = duplicate_round.exclude(pk=self.instance.pk)

            if duplicate_round.exists():
                self.add_error(
                    "identifier",
                    "Ja existe uma rodada com este identificador para este projeto.",
                )

        return cleaned_data

    def to_dto(self) -> RoundRecordDTO:
        return RoundRecordDTO(**self.cleaned_data)

    class Meta:
        model = RoundRecord
        fields = [
            "identifier",
            "title",
            "status",
            "intent",
            "next_gate",
            "spec_packet_path",
            "execution_plan_path",
            "evidence_path",
            "feedback_path",
        ]
        widgets = {
            "intent": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "identifier": "Identificador",
            "title": "Titulo",
            "status": "Status",
            "intent": "Intencao",
            "next_gate": "Proximo gate",
            "spec_packet_path": "Caminho do pacote de especificacao",
            "execution_plan_path": "Caminho do plano de execucao",
            "evidence_path": "Caminho das evidencias",
            "feedback_path": "Caminho do feedback",
        }


class AdrRecordForm(ProjectScopedModelForm):
    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get("identifier")
        project = self.project or getattr(self.instance, "project", None)

        if identifier and project:
            duplicate_adr = AdrRecord.objects.filter(
                project=project,
                identifier=identifier,
            )
            if self.instance.pk:
                duplicate_adr = duplicate_adr.exclude(pk=self.instance.pk)

            if duplicate_adr.exists():
                self.add_error(
                    "identifier",
                    "Ja existe um ADR com este identificador para este projeto.",
                )

        return cleaned_data

    def to_dto(self) -> AdrRecordDTO:
        return AdrRecordDTO(**self.cleaned_data)

    class Meta:
        model = AdrRecord
        fields = [
            "identifier",
            "title",
            "context",
            "decision",
            "consequences",
        ]
        widgets = {
            "context": forms.Textarea(attrs={"rows": 4}),
            "decision": forms.Textarea(attrs={"rows": 4}),
            "consequences": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "identifier": "Identificador",
            "title": "Titulo",
            "context": "Contexto",
            "decision": "Decisao",
            "consequences": "Consequencias",
        }


class DaiEntryForm(ProjectScopedModelForm):
    def to_dto(self) -> DaiEntryDTO:
        return DaiEntryDTO(**self.cleaned_data)

    class Meta:
        model = DaiEntry
        fields = [
            "kind",
            "title",
            "owner",
            "notes",
            "due_at",
            "closed",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "due_at": DateInput(),
        }
        labels = {
            "kind": "Tipo",
            "title": "Titulo",
            "owner": "Responsavel",
            "notes": "Observacoes",
            "due_at": "Prazo",
            "closed": "Fechado",
        }


class GovernanceProfileForm(ProjectScopedModelForm):
    next_actions_text = forms.CharField(
        required=False,
        label="Proximos passos",
        widget=forms.Textarea(attrs={"rows": 5}),
    )

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, project=project, **kwargs)
        if self.instance.pk:
            self.fields["next_actions_text"].initial = "\n".join(self.instance.next_actions)

    def clean_next_actions_text(self):
        raw_value = self.cleaned_data.get("next_actions_text", "")
        return [line.strip() for line in raw_value.splitlines() if line.strip()]

    def to_dto(self) -> GovernanceProfileDTO:
        return GovernanceProfileDTO(
            analyzed_path=self.cleaned_data["analyzed_path"],
            path_available=self.cleaned_data["path_available"],
            has_adr=self.cleaned_data["has_adr"],
            has_ddd=self.cleaned_data["has_ddd"],
            has_dai=self.cleaned_data["has_dai"],
            has_policies=self.cleaned_data["has_policies"],
            has_tool_contracts=self.cleaned_data["has_tool_contracts"],
            has_approval_matrix=self.cleaned_data["has_approval_matrix"],
            has_audit_evidence=self.cleaned_data["has_audit_evidence"],
            governance_signals=self.cleaned_data["governance_signals"],
            maturity_score=self.cleaned_data["maturity_score"],
            institutional_score=self.cleaned_data["institutional_score"],
            researcher_score=self.cleaned_data["researcher_score"],
            vibe_risk=self.cleaned_data["vibe_risk"],
            maturity_label=self.cleaned_data["maturity_label"],
            next_actions=self.cleaned_data["next_actions_text"],
        )

    class Meta:
        model = ProjectGovernanceProfile
        fields = [
            "analyzed_path",
            "path_available",
            "has_adr",
            "has_ddd",
            "has_dai",
            "has_policies",
            "has_tool_contracts",
            "has_approval_matrix",
            "has_audit_evidence",
            "governance_signals",
            "maturity_score",
            "institutional_score",
            "researcher_score",
            "vibe_risk",
            "maturity_label",
        ]
        widgets = {
            "maturity_label": forms.TextInput(),
        }
        labels = {
            "analyzed_path": "Caminho analisado",
            "path_available": "Caminho disponivel",
            "has_adr": "Possui ADR",
            "has_ddd": "Possui DDD",
            "has_dai": "Possui DAI",
            "has_policies": "Possui politicas",
            "has_tool_contracts": "Possui contratos de ferramenta",
            "has_approval_matrix": "Possui matriz de aprovacao",
            "has_audit_evidence": "Possui evidencias de auditoria",
            "governance_signals": "Sinais de governanca",
            "maturity_score": "Score de maturidade",
            "institutional_score": "Score institucional",
            "researcher_score": "Score do pesquisador",
            "vibe_risk": "Risco de vibe",
            "maturity_label": "Rotulo de maturidade",
        }


class ProjectMembershipForm(ProjectScopedModelForm):
    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, project=project, **kwargs)
        user_queryset = get_user_model().objects.order_by("username")

        existing_member_ids = ProjectMembership.objects.filter(project=self.project)
        if self.instance.pk:
            existing_member_ids = existing_member_ids.exclude(pk=self.instance.pk)

        excluded_user_ids = list(existing_member_ids.values_list("user_id", flat=True))
        if self.project and self.project.responsible_user_id:
            excluded_user_ids.append(self.project.responsible_user_id)

        if self.instance.pk and self.instance.user_id:
            self.fields["user"].queryset = user_queryset.exclude(
                id__in=[user_id for user_id in excluded_user_ids if user_id != self.instance.user_id]
            )
        else:
            self.fields["user"].queryset = user_queryset.exclude(id__in=excluded_user_ids)

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get("user")
        project = self.project or getattr(self.instance, "project", None)

        if user and project and project.responsible_user_id == user.id:
            self.add_error("user", "O responsavel web ja participa do projeto como titular.")

        if user and project:
            duplicate_member = ProjectMembership.objects.filter(project=project, user=user)
            if self.instance.pk:
                duplicate_member = duplicate_member.exclude(pk=self.instance.pk)
            if duplicate_member.exists():
                self.add_error("user", "Este usuario ja faz parte da equipe do projeto.")

        return cleaned_data

    class Meta:
        model = ProjectMembership
        fields = ["user", "role"]
        labels = {
            "user": "Usuario",
            "role": "Papel na equipe",
        }
