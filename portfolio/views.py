from functools import wraps

from django.contrib import messages
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView, redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db.models import Prefetch
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, UpdateView

from portfolio.application.services import (
    save_adr_record,
    save_dai_entry,
    save_governance_profile,
    save_research_project,
    save_round_record,
)
from .authz import can_manage_governance, can_manage_project, can_manage_projects, can_view_portfolio
from .forms import (
    AdrRecordForm,
    DaiEntryForm,
    GovernanceProfileForm,
    PtBrAuthenticationForm,
    ProjectMembershipForm,
    ResearchProjectForm,
    RoundRecordForm,
)
from .models import AdrRecord, DaiEntry, ProjectGovernanceProfile, ProjectMembership, ResearchProject, RoundRecord


class LabGPLoginView(LoginView):
    authentication_form = PtBrAuthenticationForm
    template_name = "registration/login.html"


def portfolio_access_required(check_fn, message):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path(), reverse("login"))
            if not check_fn(request.user):
                raise PermissionDenied(message)
            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator


class PortfolioPermissionMixin(AccessMixin):
    access_check = staticmethod(can_view_portfolio)
    permission_denied_message = "Voce nao tem permissao para acessar esta area."

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not self.access_check(request.user):
            raise PermissionDenied(self.permission_denied_message)
        return super().dispatch(request, *args, **kwargs)


class ProjectManagePermissionMixin(PortfolioPermissionMixin):
    access_check = staticmethod(can_manage_projects)
    permission_denied_message = "Voce nao tem permissao para criar ou editar projetos."


class GovernanceManagePermissionMixin(PortfolioPermissionMixin):
    access_check = staticmethod(can_manage_governance)
    permission_denied_message = (
        "Voce nao tem permissao para editar rodadas, ADRs, itens DAI ou governanca."
    )


@portfolio_access_required(
    can_view_portfolio,
    "Voce nao tem permissao para visualizar o portfolio.",
)
def dashboard(request):
    projects = (
        ResearchProject.objects.select_related("governance_profile")
        .prefetch_related(
            Prefetch("dai_entries", queryset=DaiEntry.objects.order_by("closed", "-opened_at")),
            "rounds",
            "adr_records",
        )
        .order_by("title")
    )

    query = request.GET.get("q", "").strip()
    lifecycle_status = request.GET.get("lifecycle_status", "").strip()
    board_status = request.GET.get("board_status", "").strip()

    if query:
        projects = projects.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(coordinator__icontains=query)
            | Q(institution__icontains=query)
            | Q(program__icontains=query)
            | Q(line__icontains=query)
        )

    if lifecycle_status:
        projects = projects.filter(lifecycle_status=lifecycle_status)

    if board_status:
        projects = projects.filter(board_status=board_status)

    filtered_project_ids = projects.values_list("pk", flat=True)
    recent_rounds = (
        RoundRecord.objects.select_related("project")
        .filter(project_id__in=filtered_project_ids)
        .order_by("-created_at")[:6]
    )
    open_impediments = (
        DaiEntry.objects.select_related("project")
        .filter(
            project_id__in=filtered_project_ids,
            kind=DaiEntry.Kind.IMPEDIMENT,
            closed=False,
        )
        .order_by("due_at", "-opened_at")[:8]
    )

    metrics = {
        "project_count": projects.count(),
        "execution_count": projects.filter(
            lifecycle_status=ResearchProject.LifecycleStatus.EXECUTION
        ).count(),
        "open_impediments": open_impediments.count(),
        "governed_projects": projects.filter(
            governance_profile__governance_signals__gte=4
        ).count(),
        "active_rounds": RoundRecord.objects.filter(
            project_id__in=filtered_project_ids,
            status=RoundRecord.Status.ACTIVE,
        ).count(),
    }

    context = {
        "projects": projects,
        "recent_rounds": recent_rounds,
        "open_impediments": open_impediments,
        "metrics": metrics,
        "filter_state": {
            "q": query,
            "lifecycle_status": lifecycle_status,
            "board_status": board_status,
        },
        "filter_options": {
            "lifecycle_statuses": ResearchProject.LifecycleStatus.choices,
            "board_statuses": ResearchProject.BoardStatus.choices,
        },
        "filters_active": any([query, lifecycle_status, board_status]),
    }
    return render(request, "portfolio/dashboard.html", context)

@portfolio_access_required(
    can_view_portfolio,
    "Voce nao tem permissao para visualizar projetos.",
)
def project_detail(request, slug):
    project = get_object_or_404(
        ResearchProject.objects.select_related("governance_profile", "responsible_user").prefetch_related(
            "adr_records",
            "dai_entries",
            Prefetch("memberships", queryset=ProjectMembership.objects.select_related("user").order_by("role", "user__username")),
            "rounds",
        ),
        slug=slug,
    )
    rounds = list(project.rounds.all())
    dai_entries = list(project.dai_entries.all())
    active_round = next(
        (round_record for round_record in rounds if round_record.status == RoundRecord.Status.ACTIVE),
        None,
    )
    latest_round = rounds[0] if rounds else None
    open_impediments = [entry for entry in dai_entries if not entry.closed and entry.kind == DaiEntry.Kind.IMPEDIMENT]
    governance_actions = (
        project.governance_profile.next_actions[:3]
        if getattr(project, "governance_profile", None)
        else []
    )
    return render(
        request,
        "portfolio/project_detail.html",
        {
            "project": project,
            "can_edit_project": can_manage_project(request.user, project),
            "active_round": active_round,
            "latest_round": latest_round,
            "open_impediments": open_impediments,
            "governance_actions_preview": governance_actions,
        },
    )


class ProjectCreateView(ProjectManagePermissionMixin, CreateView):
    model = ResearchProject
    form_class = ResearchProjectForm
    template_name = "portfolio/project_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Novo projeto"
        context["submit_label"] = "Criar projeto"
        return context

    def form_valid(self, form):
        self.object = save_research_project(form.to_dto(), responsible_user=self.request.user)
        messages.success(self.request, "Projeto criado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse("portfolio:project_detail", kwargs={"slug": self.object.slug})


class ProjectUpdateView(ProjectManagePermissionMixin, UpdateView):
    model = ResearchProject
    form_class = ResearchProjectForm
    template_name = "portfolio/project_form.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar projeto: {self.object.title}"
        context["submit_label"] = "Salvar alteracoes"
        return context

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.object = self.get_object()
        if not can_manage_project(request.user, self.object):
            raise PermissionDenied("Voce nao tem permissao para editar este projeto.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        self.object = save_research_project(form.to_dto(), instance=self.object)
        messages.success(self.request, "Projeto atualizado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse("portfolio:project_detail", kwargs={"slug": self.object.slug})


class ProjectScopedMixin:
    def dispatch(self, request, *args, **kwargs):
        if not hasattr(self, "project"):
            self.project = get_object_or_404(ResearchProject, slug=kwargs["slug"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["project"] = self.project
        context["page_title"] = f"Nova rodada para {self.project.title}"
        context["submit_label"] = "Abrir rodada"
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["project"] = self.project
        return kwargs

    def get_success_url(self):
        return reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})


class OwnedProjectScopedMixin(ProjectScopedMixin):
    permission_denied_message = "Voce nao tem permissao para gerir a equipe deste projeto."

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(
            ResearchProject.objects.select_related("responsible_user"),
            slug=kwargs["slug"],
        )
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("login"))
        if not can_manage_project(request.user, self.project):
            raise PermissionDenied(self.permission_denied_message)
        return super().dispatch(request, *args, **kwargs)


class RoundCreateView(GovernanceManagePermissionMixin, ProjectScopedMixin, CreateView):
    model = RoundRecord
    form_class = RoundRecordForm
    template_name = "portfolio/round_form.html"

    def form_valid(self, form):
        self.object = save_round_record(self.project, form.to_dto())
        messages.success(self.request, "Rodada registrada com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class RoundUpdateView(GovernanceManagePermissionMixin, ProjectScopedMixin, UpdateView):
    model = RoundRecord
    form_class = RoundRecordForm
    template_name = "portfolio/round_form.html"
    pk_url_kwarg = "pk"

    def get_queryset(self):
        return RoundRecord.objects.filter(project=self.project)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar rodada {self.object.identifier}"
        context["submit_label"] = "Salvar rodada"
        return context

    def form_valid(self, form):
        self.object = save_round_record(self.project, form.to_dto(), instance=self.object)
        messages.success(self.request, "Rodada atualizada com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class AdrCreateView(GovernanceManagePermissionMixin, ProjectScopedMixin, CreateView):
    model = AdrRecord
    form_class = AdrRecordForm
    template_name = "portfolio/record_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Novo ADR para {self.project.title}"
        context["submit_label"] = "Registrar ADR"
        context["page_intro"] = (
            "Documente o contexto, a decisao e as consequencias para manter a trilha "
            "arquitetural do projeto acessivel pela interface web."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_adr_record(self.project, form.to_dto())
        messages.success(self.request, "ADR registrado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class AdrUpdateView(GovernanceManagePermissionMixin, ProjectScopedMixin, UpdateView):
    model = AdrRecord
    form_class = AdrRecordForm
    template_name = "portfolio/record_form.html"
    pk_url_kwarg = "pk"

    def get_queryset(self):
        return AdrRecord.objects.filter(project=self.project)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar ADR {self.object.identifier}"
        context["submit_label"] = "Salvar ADR"
        context["page_intro"] = (
            "Ajuste o registro decisorio sem perder o vinculo com o historico "
            "operacional do projeto."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_adr_record(self.project, form.to_dto(), instance=self.object)
        messages.success(self.request, "ADR atualizado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class DaiCreateView(GovernanceManagePermissionMixin, ProjectScopedMixin, CreateView):
    model = DaiEntry
    form_class = DaiEntryForm
    template_name = "portfolio/record_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Novo item DAI para {self.project.title}"
        context["submit_label"] = "Registrar item DAI"
        context["page_intro"] = (
            "Registre decisoes, acoes e impedimentos com responsavel, prazo e status "
            "de fechamento."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_dai_entry(self.project, form.to_dto())
        messages.success(self.request, "Item DAI registrado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class DaiUpdateView(GovernanceManagePermissionMixin, ProjectScopedMixin, UpdateView):
    model = DaiEntry
    form_class = DaiEntryForm
    template_name = "portfolio/record_form.html"
    pk_url_kwarg = "pk"

    def get_queryset(self):
        return DaiEntry.objects.filter(project=self.project)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar item DAI em {self.project.title}"
        context["submit_label"] = "Salvar item DAI"
        context["page_intro"] = (
            "Atualize ownership, prazo e fechamento para manter a operacao do projeto "
            "visivel no dashboard."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_dai_entry(self.project, form.to_dto(), instance=self.object)
        messages.success(self.request, "Item DAI atualizado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class GovernanceProfileCreateView(GovernanceManagePermissionMixin, ProjectScopedMixin, CreateView):
    model = ProjectGovernanceProfile
    form_class = GovernanceProfileForm
    template_name = "portfolio/governance_form.html"

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        if hasattr(self.project, "governance_profile"):
            return HttpResponseRedirect(
                reverse("portfolio:governance_update", kwargs={"slug": self.project.slug})
            )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Criar perfil de governanca para {self.project.title}"
        context["submit_label"] = "Salvar perfil"
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_governance_profile(self.project, form.to_dto())
        messages.success(self.request, "Perfil de governanca criado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})


class GovernanceProfileUpdateView(GovernanceManagePermissionMixin, ProjectScopedMixin, UpdateView):
    model = ProjectGovernanceProfile
    form_class = GovernanceProfileForm
    template_name = "portfolio/governance_form.html"

    def get_object(self, queryset=None):
        return get_object_or_404(ProjectGovernanceProfile, project=self.project)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar perfil de governanca de {self.project.title}"
        context["submit_label"] = "Salvar perfil"
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = save_governance_profile(self.project, form.to_dto(), instance=self.object)
        messages.success(self.request, "Perfil de governanca atualizado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class ProjectMembershipCreateView(ProjectManagePermissionMixin, OwnedProjectScopedMixin, CreateView):
    model = ProjectMembership
    form_class = ProjectMembershipForm
    template_name = "portfolio/record_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Adicionar membro em {self.project.title}"
        context["submit_label"] = "Adicionar membro"
        context["page_intro"] = (
            "Inclua colaboradores na equipe do projeto para compartilhar a edicao "
            "do portfolio com seguranca."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.project = self.project
        self.object.save()
        messages.success(self.request, "Membro da equipe adicionado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class ProjectMembershipUpdateView(ProjectManagePermissionMixin, OwnedProjectScopedMixin, UpdateView):
    model = ProjectMembership
    form_class = ProjectMembershipForm
    template_name = "portfolio/record_form.html"
    pk_url_kwarg = "pk"

    def get_queryset(self):
        return ProjectMembership.objects.filter(project=self.project).select_related("user")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Editar membro em {self.project.title}"
        context["submit_label"] = "Salvar membro"
        context["page_intro"] = (
            "Ajuste o papel local do colaborador sem perder a trilha de ownership "
            "do projeto."
        )
        context["cancel_url"] = reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        return context

    def form_valid(self, form):
        self.object = form.save()
        messages.success(self.request, "Membro da equipe atualizado com sucesso.")
        return HttpResponseRedirect(self.get_success_url())


class ProjectMembershipDeleteView(ProjectManagePermissionMixin, OwnedProjectScopedMixin, View):
    def post(self, request, *args, **kwargs):
        membership = get_object_or_404(
            ProjectMembership.objects.select_related("user", "project"),
            pk=kwargs["pk"],
            project=self.project,
        )
        membership.delete()
        messages.success(request, "Membro removido da equipe do projeto.")
        return HttpResponseRedirect(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )

    def get_success_url(self):
        return reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
