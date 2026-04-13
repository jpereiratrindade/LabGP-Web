from django.contrib import admin

from .authz import can_access_admin
from .models import AdrRecord, DaiEntry, ProjectGovernanceProfile, ProjectMembership, ResearchProject, RoundRecord


admin.site.site_header = "Administracao do LabGP-Web"
admin.site.site_title = "LabGP-Web Admin"
admin.site.index_title = "Backoffice do portfolio"


def _labgp_admin_has_permission(request):
    return can_access_admin(request.user)


admin.site.has_permission = _labgp_admin_has_permission


class PtBrLabelsAdminMixin:
    field_labels = {}

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change=change, **kwargs)
        for field_name, label in self.field_labels.items():
            if field_name in form.base_fields:
                form.base_fields[field_name].label = label
        return form


class AdrInline(admin.TabularInline):
    model = AdrRecord
    extra = 0


class DaiInline(admin.TabularInline):
    model = DaiEntry
    extra = 0


class RoundInline(admin.TabularInline):
    model = RoundRecord
    extra = 0


class GovernanceInline(admin.StackedInline):
    model = ProjectGovernanceProfile
    extra = 0
    can_delete = False


class MembershipInline(admin.TabularInline):
    model = ProjectMembership
    extra = 0


@admin.register(ResearchProject)
class ResearchProjectAdmin(PtBrLabelsAdminMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "responsible_user",
        "coordinator",
        "institution",
        "lifecycle_status",
        "board_status",
        "software_intensive",
    )
    list_filter = ("lifecycle_status", "board_status", "software_intensive", "institution", "responsible_user")
    search_fields = ("title", "coordinator", "program", "institution", "line", "responsible_user__username")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [MembershipInline, GovernanceInline, AdrInline, DaiInline, RoundInline]
    fieldsets = (
        ("Identificacao", {"fields": ("title", "slug", "summary", "responsible_user", "coordinator", "institution")}),
        ("Enquadramento", {"fields": ("program", "thematic_axis", "call_notice", "project_type", "line", "source_repo_path")}),
        ("Operacao", {"fields": ("lifecycle_status", "board_status", "software_intensive")}),
        ("Cronograma e entregas", {"fields": ("start_date", "end_date", "duration_months", "planned_deliverables", "delivered_deliverables", "review_meetings")}),
        ("Governanca do projeto", {"fields": ("has_methodology", "has_work_plan", "has_timeline", "has_budget_plan", "has_territorial_network", "has_data_governance", "has_validation_plan", "has_public_policy_alignment", "has_readme", "has_ci", "has_tests", "tags")}),
        ("Escopo", {"fields": ("problem_statement", "justification", "general_objective", "specific_objectives", "methodology", "work_plan_summary", "expected_deliverables_summary")}),
    )
    field_labels = {
        "title": "Titulo do projeto",
        "slug": "Slug",
        "summary": "Resumo",
        "responsible_user": "Usuario responsavel",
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
        "tags": "Tags institucionais",
        "problem_statement": "Problema",
        "justification": "Justificativa",
        "general_objective": "Objetivo geral",
        "specific_objectives": "Objetivos especificos",
        "methodology": "Metodologia",
        "work_plan_summary": "Resumo do plano de trabalho",
        "expected_deliverables_summary": "Resumo das entregas esperadas",
    }


@admin.register(ProjectMembership)
class ProjectMembershipAdmin(PtBrLabelsAdminMixin, admin.ModelAdmin):
    list_display = ("project", "user", "role", "created_at")
    list_filter = ("role", "project")
    search_fields = ("project__title", "user__username", "user__email")
    field_labels = {
        "project": "Projeto",
        "user": "Usuario",
        "role": "Papel na equipe",
    }


@admin.register(AdrRecord)
class AdrRecordAdmin(PtBrLabelsAdminMixin, admin.ModelAdmin):
    list_display = ("identifier", "title", "project", "created_at")
    search_fields = ("identifier", "title", "project__title")
    list_filter = ("project",)
    field_labels = {
        "project": "Projeto",
        "identifier": "Identificador",
        "title": "Titulo",
        "context": "Contexto",
        "decision": "Decisao",
        "consequences": "Consequencias",
    }


@admin.register(DaiEntry)
class DaiEntryAdmin(PtBrLabelsAdminMixin, admin.ModelAdmin):
    list_display = ("title", "kind", "project", "owner", "closed", "due_at")
    list_filter = ("kind", "closed", "project")
    search_fields = ("title", "owner", "project__title")
    field_labels = {
        "project": "Projeto",
        "kind": "Tipo",
        "title": "Titulo",
        "owner": "Responsavel",
        "notes": "Observacoes",
        "opened_at": "Abertura",
        "due_at": "Prazo",
        "closed": "Fechado",
        "closed_at": "Fechado em",
    }


@admin.register(RoundRecord)
class RoundRecordAdmin(PtBrLabelsAdminMixin, admin.ModelAdmin):
    list_display = ("identifier", "title", "project", "status", "next_gate", "created_at")
    list_filter = ("status", "project")
    search_fields = ("identifier", "title", "project__title")
    field_labels = {
        "project": "Projeto",
        "identifier": "Identificador",
        "title": "Titulo",
        "status": "Status",
        "intent": "Intencao",
        "next_gate": "Proximo gate",
        "spec_packet_path": "Pacote de especificacao",
        "execution_plan_path": "Plano de execucao",
        "evidence_path": "Evidencias",
        "feedback_path": "Feedback",
    }
