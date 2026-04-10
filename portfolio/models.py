import uuid

from django.conf import settings
from django.db import models
from django.template.defaultfilters import slugify
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ResearchProject(TimeStampedModel):
    class LifecycleStatus(models.TextChoices):
        PROPOSAL = "proposal", "Proposta"
        IN_REVIEW = "in_review", "Em Revisao"
        APPROVED = "approved", "Aprovado"
        EXECUTION = "execution", "Execucao"
        ANALYSIS = "analysis", "Analise"
        PUBLICATION = "publication", "Publicacao"
        CLOSED = "closed", "Encerrado"

    class BoardStatus(models.TextChoices):
        BACKLOG = "backlog", "Backlog"
        DOING = "doing", "Em andamento"
        REVIEW = "review", "Revisao"
        DONE = "done", "Concluido"
        PAUSED = "paused", "Pausado"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    responsible_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_research_projects",
    )
    coordinator = models.CharField(max_length=140, blank=True)
    institution = models.CharField(max_length=140, default="Nao informado")
    program = models.CharField(max_length=180, blank=True)
    thematic_axis = models.CharField(max_length=180, blank=True)
    call_notice = models.CharField(max_length=180, blank=True)
    project_type = models.CharField(max_length=80, default="PD&I")
    line = models.CharField(max_length=160, blank=True)
    source_repo_path = models.CharField(max_length=320, blank=True)
    lifecycle_status = models.CharField(
        max_length=20,
        choices=LifecycleStatus.choices,
        default=LifecycleStatus.PROPOSAL,
    )
    board_status = models.CharField(
        max_length=20,
        choices=BoardStatus.choices,
        default=BoardStatus.BACKLOG,
    )
    software_intensive = models.BooleanField(default=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    duration_months = models.PositiveIntegerField(default=0)
    planned_deliverables = models.PositiveIntegerField(default=0)
    delivered_deliverables = models.PositiveIntegerField(default=0)
    review_meetings = models.PositiveIntegerField(default=0)
    has_methodology = models.BooleanField(default=False)
    has_work_plan = models.BooleanField(default=False)
    has_timeline = models.BooleanField(default=False)
    has_budget_plan = models.BooleanField(default=False)
    has_territorial_network = models.BooleanField(default=False)
    has_data_governance = models.BooleanField(default=False)
    has_validation_plan = models.BooleanField(default=False)
    has_public_policy_alignment = models.BooleanField(default=False)
    has_readme = models.BooleanField(default=False)
    has_ci = models.BooleanField(default=False)
    has_tests = models.BooleanField(default=False)
    tags = models.JSONField(default=list, blank=True)
    problem_statement = models.TextField(blank=True)
    justification = models.TextField(blank=True)
    general_objective = models.TextField(blank=True)
    specific_objectives = models.TextField(blank=True)
    methodology = models.TextField(blank=True)
    work_plan_summary = models.TextField(blank=True)
    expected_deliverables_summary = models.TextField(blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title

    def is_owned_by(self, user) -> bool:
        if not getattr(user, "is_authenticated", False):
            return False
        return self.responsible_user_id == user.id

    def membership_role_for(self, user):
        if not getattr(user, "is_authenticated", False):
            return None

        memberships = self._get_prefetched_related("memberships")
        if memberships is not None:
            for membership in memberships:
                if membership.user_id == user.id:
                    return membership.role
            return None

        return (
            self.memberships.filter(user=user)
            .values_list("role", flat=True)
            .first()
        )

    def _get_prefetched_related(self, related_name):
        return getattr(self, "_prefetched_objects_cache", {}).get(related_name)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title).replace("_", "-")[:170] or str(self.id)
            slug = base_slug
            suffix = 2
            while ResearchProject.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base_slug[:165]}-{suffix}"
                suffix += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def completion_ratio(self) -> float:
        if self.planned_deliverables == 0:
            return 0.0
        return self.delivered_deliverables / self.planned_deliverables

    @property
    def open_dai_count(self) -> int:
        dai_entries = self._get_prefetched_related("dai_entries")
        if dai_entries is not None:
            return sum(1 for entry in dai_entries if not entry.closed)
        return self.dai_entries.filter(closed=False).count()

    @property
    def open_impediments_count(self) -> int:
        dai_entries = self._get_prefetched_related("dai_entries")
        if dai_entries is not None:
            return sum(
                1
                for entry in dai_entries
                if not entry.closed and entry.kind == DaiEntry.Kind.IMPEDIMENT
            )
        return self.dai_entries.filter(
            closed=False,
            kind=DaiEntry.Kind.IMPEDIMENT,
        ).count()

    @property
    def active_rounds_count(self) -> int:
        rounds = self._get_prefetched_related("rounds")
        if rounds is not None:
            return sum(1 for round_record in rounds if round_record.status == RoundRecord.Status.ACTIVE)
        return self.rounds.filter(status=RoundRecord.Status.ACTIVE).count()


class ProjectGovernanceProfile(TimeStampedModel):
    project = models.OneToOneField(
        ResearchProject,
        on_delete=models.CASCADE,
        related_name="governance_profile",
    )
    analyzed_at = models.DateTimeField(default=timezone.now)
    analyzed_path = models.CharField(max_length=320, blank=True)
    path_available = models.BooleanField(default=False)
    has_adr = models.BooleanField(default=False)
    has_ddd = models.BooleanField(default=False)
    has_dai = models.BooleanField(default=False)
    has_policies = models.BooleanField(default=False)
    has_tool_contracts = models.BooleanField(default=False)
    has_approval_matrix = models.BooleanField(default=False)
    has_audit_evidence = models.BooleanField(default=False)
    governance_signals = models.PositiveSmallIntegerField(default=0)
    maturity_score = models.PositiveSmallIntegerField(default=0)
    institutional_score = models.PositiveSmallIntegerField(default=0)
    researcher_score = models.PositiveSmallIntegerField(default=0)
    vibe_risk = models.PositiveSmallIntegerField(default=0)
    maturity_label = models.CharField(max_length=120, blank=True)
    next_actions = models.JSONField(default=list, blank=True)

    class Meta:
        verbose_name = "Perfil de governanca"
        verbose_name_plural = "Perfis de governanca"

    def __str__(self) -> str:
        return f"Governanca de {self.project.title}"

    @property
    def total_score(self) -> int:
        return round(
            (
                self.maturity_score
                + self.institutional_score
                + self.researcher_score
            )
            / 3
        )


class ProjectMembership(TimeStampedModel):
    class Role(models.TextChoices):
        LEAD = "lead", "Lideranca"
        EDITOR = "editor", "Edicao"
        OBSERVER = "observer", "Acompanhamento"

    project = models.ForeignKey(
        ResearchProject,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EDITOR,
    )

    class Meta:
        ordering = ["project__title", "user__username"]
        unique_together = [("project", "user")]
        verbose_name = "Membro do projeto"
        verbose_name_plural = "Membros do projeto"

    def __str__(self) -> str:
        return f"{self.user} em {self.project} ({self.get_role_display()})"


class AdrRecord(TimeStampedModel):
    project = models.ForeignKey(
        ResearchProject,
        on_delete=models.CASCADE,
        related_name="adr_records",
    )
    identifier = models.CharField(max_length=40)
    title = models.CharField(max_length=200)
    context = models.TextField()
    decision = models.TextField()
    consequences = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("project", "identifier")]
        verbose_name = "ADR"
        verbose_name_plural = "ADRs"

    def __str__(self) -> str:
        return f"{self.identifier} - {self.title}"


class DaiEntry(TimeStampedModel):
    class Kind(models.TextChoices):
        DECISION = "decision", "Decisao"
        ACTION = "action", "Acao"
        IMPEDIMENT = "impediment", "Impedimento"

    project = models.ForeignKey(
        ResearchProject,
        on_delete=models.CASCADE,
        related_name="dai_entries",
    )
    kind = models.CharField(max_length=20, choices=Kind.choices)
    title = models.CharField(max_length=200)
    owner = models.CharField(max_length=140, blank=True)
    notes = models.TextField(blank=True)
    opened_at = models.DateTimeField(default=timezone.now)
    due_at = models.DateField(null=True, blank=True)
    closed = models.BooleanField(default=False)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["closed", "-opened_at"]
        verbose_name = "DAI"
        verbose_name_plural = "DAIs"

    def __str__(self) -> str:
        return f"{self.get_kind_display()} - {self.title}"


class RoundRecord(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        ACTIVE = "active", "Ativa"
        REVIEWED = "reviewed", "Revisada"
        PROMOTED = "promoted", "Promovida"
        ARCHIVED = "archived", "Arquivada"

    project = models.ForeignKey(
        ResearchProject,
        on_delete=models.CASCADE,
        related_name="rounds",
    )
    identifier = models.CharField(max_length=40)
    title = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    intent = models.TextField(blank=True)
    next_gate = models.CharField(max_length=160, blank=True)
    spec_packet_path = models.CharField(max_length=320, blank=True)
    execution_plan_path = models.CharField(max_length=320, blank=True)
    evidence_path = models.CharField(max_length=320, blank=True)
    feedback_path = models.CharField(max_length=320, blank=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("project", "identifier")]
        verbose_name = "Rodada"
        verbose_name_plural = "Rodadas"

    def __str__(self) -> str:
        return f"{self.identifier} - {self.title}"
