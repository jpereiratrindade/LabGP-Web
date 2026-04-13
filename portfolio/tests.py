from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.template import Context, Template
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from portfolio.application.dtos import DaiEntryDTO, ResearchProjectDTO
from portfolio.application.services import save_dai_entry, save_research_project
from .authz import (
    GROUP_ADMINISTRADORES,
    GROUP_COORDENADORES,
    GROUP_GOVERNANCA,
    GROUP_LEITURA,
    sync_portfolio_groups,
)
from .models import AdrRecord, DaiEntry, ProjectGovernanceProfile, ProjectMembership, ResearchProject, RoundRecord


class DashboardViewTests(TestCase):
    def setUp(self):
        sync_portfolio_groups()
        self.user = get_user_model().objects.create_user(
            username="tester",
            password="senha-forte-123",
        )
        self.assign_group(self.user, GROUP_LEITURA)
        self.project = ResearchProject.objects.create(
            title="Projeto Teste",
            coordinator="Equipe Teste",
            institution="Embrapa",
        )
        ProjectGovernanceProfile.objects.create(
            project=self.project,
            governance_signals=4,
            maturity_score=70,
            institutional_score=75,
            researcher_score=80,
        )

    def assign_group(self, user, group_name):
        user.groups.add(Group.objects.get(name=group_name))

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("portfolio:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_dashboard_loads(self):
        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(reverse("portfolio:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "LabGP-Web")
        self.assertContains(response, self.project.title)

    def test_project_detail_loads(self):
        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.project.title)

    def test_project_detail_shows_extended_project_metadata(self):
        self.project.source_repo_path = "/repos/projeto-teste"
        self.project.justification = "Projeto relevante para a governanca."
        self.project.specific_objectives = "Objetivo A; Objetivo B"
        self.project.work_plan_summary = "Plano em ciclos curtos."
        self.project.expected_deliverables_summary = "Painel e trilha operacional."
        self.project.has_readme = True
        self.project.has_ci = True
        self.project.has_tests = True
        self.project.tags = ["GSDD", "Sister"]
        self.project.save()

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/repos/projeto-teste")
        self.assertContains(response, "Projeto relevante para a governanca.")
        self.assertContains(response, "Plano em ciclos curtos.")
        self.assertContains(response, "GSDD")
        self.assertContains(response, "README")

    def test_login_page_uses_portuguese_labels(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Usuario")
        self.assertContains(response, "Senha")

    def test_project_create_view_uses_portuguese_labels(self):
        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_COORDENADORES)
        response = self.client.get(reverse("portfolio:project_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Titulo do projeto")
        self.assertContains(response, "Instituicao")
        self.assertContains(response, "Projeto intensivo em software")
        self.assertContains(response, "Caminho do repositorio fonte")
        self.assertContains(response, "Possui README")
        self.assertContains(response, "Tags institucionais")
        self.assertContains(response, "Nucleo do projeto")
        self.assertContains(response, "Fase, tempo e entregas")
        self.assertContains(response, "Sinais de maturidade")
        self.assertContains(response, "Problema, objetivos e plano")

    def test_project_create_view_creates_project(self):
        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_COORDENADORES)
        response = self.client.post(
            reverse("portfolio:project_create"),
            {
                "title": "Novo Projeto Web",
                "summary": "Projeto criado pela interface.",
                "coordinator": "Coordenacao Teste",
                "institution": "Embrapa",
                "program": "Programa Teste",
                "thematic_axis": "Eixo Teste",
                "call_notice": "Edital Teste",
                "project_type": "PD&I",
                "line": "Linha Teste",
                "source_repo_path": "/repos/labgp-web",
                "lifecycle_status": ResearchProject.LifecycleStatus.PROPOSAL,
                "board_status": ResearchProject.BoardStatus.BACKLOG,
                "software_intensive": "on",
                "duration_months": 12,
                "planned_deliverables": 2,
                "delivered_deliverables": 0,
                "review_meetings": 0,
                "has_readme": "on",
                "has_ci": "on",
                "has_tests": "on",
                "justification": "Justificativa institucional",
                "general_objective": "Objetivo",
                "specific_objectives": "Objetivos especificos",
                "methodology": "Metodo",
                "work_plan_summary": "Plano de trabalho resumido",
                "expected_deliverables_summary": "Entregas esperadas resumidas",
                "tags_text": "FINEP\nSister",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        project = ResearchProject.objects.get(title="Novo Projeto Web")
        self.assertEqual(project.responsible_user, self.user)
        self.assertEqual(project.source_repo_path, "/repos/labgp-web")
        self.assertEqual(project.tags, ["FINEP", "Sister"])
        self.assertTrue(project.has_readme)
        self.assertTrue(project.has_ci)
        self.assertTrue(project.has_tests)

    def test_project_owner_can_edit_owned_project(self):
        coordinator_user = get_user_model().objects.create_user(
            username="coordenador-dono",
            password="senha-forte-123",
        )
        self.assign_group(coordinator_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto com dono",
            institution="Embrapa",
            responsible_user=coordinator_user,
        )

        self.client.login(username="coordenador-dono", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_update", kwargs={"slug": owned_project.slug})
        )

        self.assertEqual(response.status_code, 200)

    def test_coordinator_cannot_edit_project_owned_by_another_user(self):
        owner_user = get_user_model().objects.create_user(
            username="dono",
            password="senha-forte-123",
        )
        outsider_user = get_user_model().objects.create_user(
            username="coordenador-fora",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        self.assign_group(outsider_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto restrito",
            institution="Embrapa",
            responsible_user=owner_user,
        )

        self.client.login(username="coordenador-fora", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_update", kwargs={"slug": owned_project.slug})
        )

        self.assertEqual(response.status_code, 403)

    def test_dashboard_filters_projects_by_search_text(self):
        ResearchProject.objects.create(
            title="Projeto de Visao Computacional",
            institution="Embrapa",
            coordinator="Equipe IA",
        )
        ResearchProject.objects.create(
            title="Projeto de Bioinsumos",
            institution="Embrapa",
            coordinator="Equipe Campo",
        )

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(reverse("portfolio:dashboard"), {"q": "Visao"})

        self.assertEqual(response.status_code, 200)
        projects = list(response.context["projects"])
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0].title, "Projeto de Visao Computacional")
        self.assertContains(response, "Exibindo 1 projeto")

    def test_dashboard_filters_projects_by_statuses(self):
        proposal_project = ResearchProject.objects.create(
            title="Projeto em proposta",
            institution="Embrapa",
            lifecycle_status=ResearchProject.LifecycleStatus.PROPOSAL,
            board_status=ResearchProject.BoardStatus.BACKLOG,
        )
        execution_project = ResearchProject.objects.create(
            title="Projeto em execucao",
            institution="Embrapa",
            lifecycle_status=ResearchProject.LifecycleStatus.EXECUTION,
            board_status=ResearchProject.BoardStatus.DOING,
        )

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:dashboard"),
            {
                "lifecycle_status": ResearchProject.LifecycleStatus.EXECUTION,
                "board_status": ResearchProject.BoardStatus.DOING,
            },
        )

        self.assertEqual(response.status_code, 200)
        projects = list(response.context["projects"])
        self.assertEqual(projects, [execution_project])
        self.assertNotIn(proposal_project, projects)

    def test_round_create_view_creates_round(self):
        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:round_create", kwargs={"slug": self.project.slug}),
            {
                "identifier": "round-123",
                "title": "Rodada de teste",
                "status": "active",
                "intent": "Testar abertura de rodada.",
                "next_gate": "Validacao",
                "spec_packet_path": "spec.md",
                "execution_plan_path": "plan.md",
                "evidence_path": "evidence.json",
                "feedback_path": "feedback.md",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "round-123")

    def test_round_create_view_rejects_duplicate_identifier_for_same_project(self):
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-123",
            title="Rodada existente",
            status=RoundRecord.Status.ACTIVE,
        )

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:round_create", kwargs={"slug": self.project.slug}),
            {
                "identifier": "round-123",
                "title": "Rodada duplicada",
                "status": RoundRecord.Status.ACTIVE,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Ja existe uma rodada com este identificador para este projeto.",
        )
        self.assertEqual(
            RoundRecord.objects.filter(project=self.project, identifier="round-123").count(),
            1,
        )

    def test_round_update_view_updates_existing_round(self):
        round_record = RoundRecord.objects.create(
            project=self.project,
            identifier="round-123",
            title="Rodada inicial",
            status=RoundRecord.Status.ACTIVE,
            next_gate="Validacao",
        )

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:round_update", kwargs={"slug": self.project.slug, "pk": round_record.pk}),
            {
                "identifier": "round-123",
                "title": "Rodada revisada",
                "status": RoundRecord.Status.REVIEWED,
                "intent": "Atualizar leitura operacional.",
                "next_gate": "Promocao",
                "spec_packet_path": "spec-v2.md",
                "execution_plan_path": "plan-v2.md",
                "evidence_path": "evidence-v2.json",
                "feedback_path": "feedback-v2.md",
            },
            follow=True,
        )

        round_record.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(round_record.title, "Rodada revisada")
        self.assertEqual(round_record.status, RoundRecord.Status.REVIEWED)
        self.assertContains(response, "Rodada atualizada com sucesso.")

    def test_project_detail_shows_operational_status_summary(self):
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-active",
            title="Rodada ativa",
            status=RoundRecord.Status.ACTIVE,
            intent="Fechar o fluxo da rodada.",
            next_gate="Validacao",
        )
        DaiEntry.objects.create(
            project=self.project,
            kind=DaiEntry.Kind.IMPEDIMENT,
            title="Dependencia externa",
            owner="Equipe X",
        )
        self.project.governance_profile.maturity_label = "Governanca em consolidacao"
        self.project.governance_profile.next_actions = [
            "Fechar rodada ativa",
            "Revisar evidencia principal",
        ]
        self.project.governance_profile.save(update_fields=["maturity_label", "next_actions"])

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Leitura operacional")
        self.assertContains(response, "round-active")
        self.assertContains(response, "Dependencia externa")
        self.assertContains(response, "Fechar rodada ativa")

    def test_project_detail_renders_round_artifact_links(self):
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-artifacts",
            title="Rodada com artefatos",
            status=RoundRecord.Status.ACTIVE,
            spec_packet_path="/tmp/spec.md",
            execution_plan_path="https://example.com/plan.md",
            evidence_path="/tmp/evidence.json",
            feedback_path="/tmp/feedback.md",
        )

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="file:///tmp/spec.md"', html=False)
        self.assertContains(response, 'href="https://example.com/plan.md"', html=False)
        self.assertContains(response, ">spec.md<", html=False)
        self.assertContains(response, ">evidence.json<", html=False)

    def test_dashboard_empty_state_offers_first_project_cta(self):
        ResearchProject.objects.all().delete()

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_COORDENADORES)
        response = self.client.get(reverse("portfolio:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "O portfolio ainda esta vazio")
        self.assertContains(response, "Registrar primeiro projeto")

    def test_project_detail_empty_states_offer_governance_actions(self):
        other_project = ResearchProject.objects.create(
            title="Projeto sem trilhas",
            institution="Embrapa",
        )

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": other_project.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Abrir primeira rodada")
        self.assertContains(response, "Criar perfil de governanca")
        self.assertContains(response, "Registre a primeira decisao")
        self.assertContains(response, "Use DAI para tornar visiveis decisoes")

    def test_dashboard_counts_only_active_rounds_in_active_metric(self):
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-active",
            title="Rodada ativa",
            status=RoundRecord.Status.ACTIVE,
        )
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-reviewed",
            title="Rodada revisada",
            status=RoundRecord.Status.REVIEWED,
        )
        RoundRecord.objects.create(
            project=self.project,
            identifier="round-archived",
            title="Rodada arquivada",
            status=RoundRecord.Status.ARCHIVED,
        )

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(reverse("portfolio:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["metrics"]["active_rounds"], 1)

    def test_open_impediments_count_uses_prefetched_dai_entries_without_extra_queries(self):
        DaiEntry.objects.create(
            project=self.project,
            kind=DaiEntry.Kind.IMPEDIMENT,
            title="Impedimento aberto",
            closed=False,
        )
        DaiEntry.objects.create(
            project=self.project,
            kind=DaiEntry.Kind.ACTION,
            title="Acao aberta",
            closed=False,
        )

        project = ResearchProject.objects.prefetch_related("dai_entries").get(pk=self.project.pk)

        with CaptureQueriesContext(connection) as queries:
            count = project.open_impediments_count

        self.assertEqual(count, 1)
        self.assertEqual(len(queries), 0)

    def test_governance_profile_create_view_creates_profile(self):
        other_project = ResearchProject.objects.create(
            title="Projeto Sem Perfil",
            institution="Embrapa",
        )

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:governance_create", kwargs={"slug": other_project.slug}),
            {
                "analyzed_path": "/repos/projeto-sem-perfil",
                "path_available": "on",
                "has_adr": "on",
                "has_dai": "on",
                "governance_signals": 3,
                "maturity_score": 66,
                "institutional_score": 70,
                "researcher_score": 72,
                "vibe_risk": 20,
                "maturity_label": "Em consolidacao",
                "next_actions_text": "formalizar evidencias\nvalidar matriz",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        profile = ProjectGovernanceProfile.objects.get(project=other_project)
        self.assertEqual(profile.maturity_label, "Em consolidacao")
        self.assertEqual(profile.next_actions, ["formalizar evidencias", "validar matriz"])

    def test_adr_create_view_creates_record(self):
        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:adr_create", kwargs={"slug": self.project.slug}),
            {
                "identifier": "ADR-0099",
                "title": "Definir estrategia de publicacao",
                "context": "Projeto precisa registrar a decisao.",
                "decision": "Publicar os artefatos principais em repositorio institucional.",
                "consequences": "Facilita auditoria e transferencia.",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            AdrRecord.objects.filter(project=self.project, identifier="ADR-0099").exists()
        )

    def test_dai_update_view_sets_closed_at_when_entry_is_closed(self):
        dai = DaiEntry.objects.create(
            project=self.project,
            kind=DaiEntry.Kind.IMPEDIMENT,
            title="Aguardar validacao",
            closed=False,
        )

        self.client.login(username="tester", password="senha-forte-123")
        self.assign_group(self.user, GROUP_GOVERNANCA)
        response = self.client.post(
            reverse("portfolio:dai_update", kwargs={"slug": self.project.slug, "pk": dai.pk}),
            {
                "kind": DaiEntry.Kind.IMPEDIMENT,
                "title": "Aguardar validacao",
                "owner": "Equipe",
                "notes": "Validado pela equipe ampliada.",
                "closed": "on",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        dai.refresh_from_db()
        self.assertTrue(dai.closed)
        self.assertIsNotNone(dai.closed_at)

    def test_groups_are_created_for_access_control(self):
        groups = set(Group.objects.values_list("name", flat=True))

        self.assertTrue(
            {GROUP_ADMINISTRADORES, GROUP_GOVERNANCA, GROUP_COORDENADORES, GROUP_LEITURA}.issubset(groups)
        )

    def test_authenticated_user_without_group_cannot_access_dashboard(self):
        restricted_user = get_user_model().objects.create_user(
            username="sem-grupo",
            password="senha-forte-123",
        )
        self.client.login(username="sem-grupo", password="senha-forte-123")

        response = self.client.get(reverse("portfolio:dashboard"))

        self.assertEqual(response.status_code, 403)

    def test_leitura_user_cannot_open_project_creation(self):
        self.client.login(username="tester", password="senha-forte-123")

        response = self.client.get(reverse("portfolio:project_create"))

        self.assertEqual(response.status_code, 403)

    def test_governanca_user_can_edit_operational_records_but_not_projects(self):
        round_record = RoundRecord.objects.create(
            project=self.project,
            identifier="round-governanca",
            title="Rodada governanca",
            status=RoundRecord.Status.ACTIVE,
        )
        governance_user = get_user_model().objects.create_user(
            username="governanca",
            password="senha-forte-123",
        )
        self.assign_group(governance_user, GROUP_GOVERNANCA)
        self.client.login(username="governanca", password="senha-forte-123")

        project_response = self.client.get(reverse("portfolio:project_create"))
        round_response = self.client.get(
            reverse("portfolio:round_create", kwargs={"slug": self.project.slug})
        )
        round_update_response = self.client.get(
            reverse("portfolio:round_update", kwargs={"slug": self.project.slug, "pk": round_record.pk})
        )

        self.assertEqual(project_response.status_code, 403)
        self.assertEqual(round_response.status_code, 200)
        self.assertEqual(round_update_response.status_code, 200)

    def test_project_detail_hides_edit_link_for_non_owner_coordinator(self):
        owner_user = get_user_model().objects.create_user(
            username="dono-detalhe",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        self.project.responsible_user = owner_user
        self.project.save(update_fields=["responsible_user"])
        self.assign_group(self.user, GROUP_COORDENADORES)

        self.client.login(username="tester", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_detail", kwargs={"slug": self.project.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Editar projeto")

    def test_project_collaborator_with_edit_role_can_edit_project(self):
        owner_user = get_user_model().objects.create_user(
            username="dono-colaborativo",
            password="senha-forte-123",
        )
        collaborator_user = get_user_model().objects.create_user(
            username="colaborador-editor",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        self.assign_group(collaborator_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto colaborativo",
            institution="Embrapa",
            responsible_user=owner_user,
        )
        ProjectMembership.objects.create(
            project=owned_project,
            user=collaborator_user,
            role=ProjectMembership.Role.EDITOR,
        )

        self.client.login(username="colaborador-editor", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_update", kwargs={"slug": owned_project.slug})
        )

        self.assertEqual(response.status_code, 200)

    def test_project_observer_cannot_edit_project(self):
        owner_user = get_user_model().objects.create_user(
            username="dono-observer",
            password="senha-forte-123",
        )
        observer_user = get_user_model().objects.create_user(
            username="colaborador-observer",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        self.assign_group(observer_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto observador",
            institution="Embrapa",
            responsible_user=owner_user,
        )
        ProjectMembership.objects.create(
            project=owned_project,
            user=observer_user,
            role=ProjectMembership.Role.OBSERVER,
        )

        self.client.login(username="colaborador-observer", password="senha-forte-123")
        response = self.client.get(
            reverse("portfolio:project_update", kwargs={"slug": owned_project.slug})
        )

        self.assertEqual(response.status_code, 403)

    def test_project_owner_can_add_team_member_via_interface(self):
        owner_user = get_user_model().objects.create_user(
            username="dono-equipe",
            password="senha-forte-123",
        )
        new_member = get_user_model().objects.create_user(
            username="novo-membro",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto equipe",
            institution="Embrapa",
            responsible_user=owner_user,
        )

        self.client.login(username="dono-equipe", password="senha-forte-123")
        response = self.client.post(
            reverse("portfolio:project_membership_create", kwargs={"slug": owned_project.slug}),
            {
                "user": new_member.pk,
                "role": ProjectMembership.Role.LEAD,
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        membership = ProjectMembership.objects.get(project=owned_project, user=new_member)
        self.assertEqual(membership.role, ProjectMembership.Role.LEAD)

    def test_non_owner_coordinator_cannot_manage_team_members(self):
        owner_user = get_user_model().objects.create_user(
            username="dono-time",
            password="senha-forte-123",
        )
        outsider_user = get_user_model().objects.create_user(
            username="fora-time",
            password="senha-forte-123",
        )
        candidate_user = get_user_model().objects.create_user(
            username="candidato-time",
            password="senha-forte-123",
        )
        self.assign_group(owner_user, GROUP_COORDENADORES)
        self.assign_group(outsider_user, GROUP_COORDENADORES)
        owned_project = ResearchProject.objects.create(
            title="Projeto time restrito",
            institution="Embrapa",
            responsible_user=owner_user,
        )

        self.client.login(username="fora-time", password="senha-forte-123")
        response = self.client.post(
            reverse("portfolio:project_membership_create", kwargs={"slug": owned_project.slug}),
            {
                "user": candidate_user.pk,
                "role": ProjectMembership.Role.EDITOR,
            },
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            ProjectMembership.objects.filter(project=owned_project, user=candidate_user).exists()
        )


class PortfolioTemplateFiltersTests(TestCase):
    def test_artifact_href_keeps_web_urls_and_wraps_file_paths(self):
        rendered = Template(
            "{% load portfolio_extras %}{{ local|artifact_href }}|{{ remote|artifact_href }}"
        ).render(Context({"local": "/tmp/spec.md", "remote": "https://example.com/spec.md"}))

        self.assertEqual(rendered, "file:///tmp/spec.md|https://example.com/spec.md")

    def test_artifact_label_returns_last_path_segment(self):
        rendered = Template(
            "{% load portfolio_extras %}{{ value|artifact_label }}"
        ).render(Context({"value": "/tmp/pacotes/spec-final.md"}))

        self.assertEqual(rendered, "spec-final.md")


class PortfolioApplicationServiceTests(TestCase):
    def test_save_research_project_persists_from_dto(self):
        responsible_user = get_user_model().objects.create_user(
            username="responsavel-dto",
            password="senha-forte-123",
        )
        dto = ResearchProjectDTO(
            title="Projeto via DTO",
            summary="Resumo DTO",
            coordinator="Equipe DTO",
            institution="Embrapa",
            program="Programa DTO",
            thematic_axis="Eixo DTO",
            call_notice="Edital DTO",
            project_type="PD&I",
            line="Linha DTO",
            source_repo_path="/repos/dto",
            lifecycle_status=ResearchProject.LifecycleStatus.PROPOSAL,
            board_status=ResearchProject.BoardStatus.BACKLOG,
            software_intensive=True,
            start_date=None,
            end_date=None,
            duration_months=18,
            planned_deliverables=4,
            delivered_deliverables=1,
            review_meetings=2,
            has_methodology=True,
            has_work_plan=True,
            has_timeline=False,
            has_budget_plan=False,
            has_territorial_network=True,
            has_data_governance=True,
            has_validation_plan=False,
            has_public_policy_alignment=True,
            has_readme=True,
            has_ci=True,
            has_tests=True,
            tags=["DTO", "GSDD"],
            problem_statement="Problema mapeado",
            justification="Justificativa via DTO",
            general_objective="Objetivo geral",
            specific_objectives="Objetivos especificos via DTO",
            methodology="Metodo em rounds",
            work_plan_summary="Plano resumido via DTO",
            expected_deliverables_summary="Entregas via DTO",
        )

        project = save_research_project(dto, responsible_user=responsible_user)

        self.assertEqual(project.title, "Projeto via DTO")
        self.assertEqual(project.institution, "Embrapa")
        self.assertTrue(project.has_work_plan)
        self.assertEqual(project.source_repo_path, "/repos/dto")
        self.assertEqual(project.tags, ["DTO", "GSDD"])
        self.assertEqual(project.responsible_user, responsible_user)

    def test_save_dai_entry_sets_closed_at_from_dto(self):
        project = ResearchProject.objects.create(
            title="Projeto DTO DAI",
            institution="Embrapa",
        )
        dto = DaiEntryDTO(
            kind=DaiEntry.Kind.IMPEDIMENT,
            title="Impedimento DTO",
            owner="Equipe DTO",
            notes="Fechamento controlado por servico.",
            due_at=None,
            closed=True,
        )

        dai = save_dai_entry(project, dto)

        self.assertTrue(dai.closed)
        self.assertIsNotNone(dai.closed_at)


class AdminLocalizationTests(TestCase):
    def setUp(self):
        sync_portfolio_groups()
        self.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="senha-admin-123",
        )

    def test_admin_index_uses_portuguese_branding(self):
        self.client.login(username="admin", password="senha-admin-123")

        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Administracao do LabGP-Web")
        self.assertContains(response, "Backoffice do portfolio")

    def test_admin_project_form_uses_portuguese_labels(self):
        self.client.login(username="admin", password="senha-admin-123")

        response = self.client.get(reverse("admin:portfolio_researchproject_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Titulo do projeto")
        self.assertContains(response, "Instituicao")
        self.assertContains(response, "Projeto intensivo em software")

    def test_staff_user_without_admin_group_cannot_access_admin(self):
        staff_user = get_user_model().objects.create_user(
            username="staff-sem-admin",
            password="senha-admin-123",
            is_staff=True,
        )
        self.client.login(username="staff-sem-admin", password="senha-admin-123")

        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 302)

    def test_staff_user_in_admin_group_can_access_admin(self):
        staff_user = get_user_model().objects.create_user(
            username="staff-admin",
            password="senha-admin-123",
            is_staff=True,
        )
        staff_user.groups.add(Group.objects.get(name=GROUP_ADMINISTRADORES))
        self.client.login(username="staff-admin", password="senha-admin-123")

        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Administracao do LabGP-Web")
