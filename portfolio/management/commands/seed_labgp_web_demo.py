from django.core.management.base import BaseCommand
from django.utils import timezone

from portfolio.models import AdrRecord, DaiEntry, ProjectGovernanceProfile, ResearchProject, RoundRecord


class Command(BaseCommand):
    help = "Cria dados de demonstracao para o primeiro MVP do LabGP-Web."

    def handle(self, *args, **options):
        project, created = ResearchProject.objects.get_or_create(
            title="Resiliencia_FINEP",
            defaults={
                "summary": (
                    "Sistema de Inteligencia multiunidades para recuperacao de pastagens "
                    "e resiliencia de sistemas socioecologicos."
                ),
                "coordinator": "Jose Pedro Pereira Trindade",
                "institution": "Embrapa Pecuaria Sul",
                "program": "Resiliencia e Recuperacao de Pastagens",
                "thematic_axis": "Cadeias Agroindustriais Sustentaveis",
                "call_notice": "FINEP - Linha Tematica 1",
                "line": "Sistema de Inteligencia para Recuperacao de Pastagens e Resiliencia",
                "lifecycle_status": ResearchProject.LifecycleStatus.IN_REVIEW,
                "board_status": ResearchProject.BoardStatus.DOING,
                "software_intensive": True,
                "planned_deliverables": 5,
                "delivered_deliverables": 1,
                "review_meetings": 3,
                "has_methodology": True,
                "has_work_plan": True,
                "has_timeline": True,
                "has_budget_plan": False,
                "has_territorial_network": True,
                "has_data_governance": True,
                "has_validation_plan": True,
                "has_public_policy_alignment": True,
                "has_readme": True,
                "has_ci": False,
                "has_tests": False,
                "tags": ["FINEP", "Resiliencia", "Multiunidades", "Sister"],
                "general_objective": (
                    "Desenvolver e demonstrar um sistema de inteligencia para "
                    "recuperacao de pastagens e resiliencia."
                ),
                "methodology": (
                    "Operacao em rodadas governadas, integrando dados, protocolos, "
                    "monitoramento, validacao e portifolio."
                ),
            },
        )
        if not created:
            project.slug = ""
            project.save()

        ProjectGovernanceProfile.objects.update_or_create(
            project=project,
            defaults={
                "analyzed_at": timezone.now(),
                "analyzed_path": str(project.source_repo_path or "/repos/Resiliencia_FINEP"),
                "path_available": True,
                "has_adr": True,
                "has_ddd": True,
                "has_dai": True,
                "has_policies": False,
                "has_tool_contracts": False,
                "has_approval_matrix": False,
                "has_audit_evidence": True,
                "governance_signals": 5,
                "maturity_score": 72,
                "institutional_score": 74,
                "researcher_score": 81,
                "vibe_risk": 28,
                "maturity_label": "Governanca documental consistente",
                "next_actions": [
                    "formalizar matrix de aprovacao",
                    "estruturar contratos de uso de artefatos",
                    "migrar rounds para interface web",
                ],
            },
        )

        AdrRecord.objects.get_or_create(
            project=project,
            identifier="ADR-0001",
            defaults={
                "title": "LabGP-Web como camada web inicial do projeto",
                "context": "Necessidade de interface web para rounds, versoes e governanca.",
                "decision": "Adotar Django como base do primeiro MVP web.",
                "consequences": "Permite operacao segura, admin forte e integracao futura com Sister.",
            },
        )
        AdrRecord.objects.get_or_create(
            project=project,
            identifier="ADR-0002",
            defaults={
                "title": "Round como unidade operacional minima",
                "context": "A proposta precisa de rastreabilidade para mudancas e versoes.",
                "decision": "Tratar rodada como objeto central do fluxo governado.",
                "consequences": "Versoes, evidencias e feedback passam a ser conectados ao projeto.",
            },
        )

        DaiEntry.objects.get_or_create(
            project=project,
            kind=DaiEntry.Kind.ACTION,
            title="Estruturar MVP inicial do LabGP-Web",
            defaults={
                "owner": "Jose Pedro Pereira Trindade",
                "notes": "Scaffold inicial em Django com projetos, ADR, DAI e rounds.",
                "closed": False,
            },
        )
        DaiEntry.objects.get_or_create(
            project=project,
            kind=DaiEntry.Kind.IMPEDIMENT,
            title="Validar arquitetura futura com equipe ampliada",
            defaults={
                "owner": "Equipe proponente",
                "notes": "Confirmar se o LabGP-Web permanece autonomo antes da integracao com Sister.",
                "closed": False,
            },
        )

        RoundRecord.objects.get_or_create(
            project=project,
            identifier="round-001",
            defaults={
                "title": "Traducao do ciclo SpecLab para o projeto",
                "status": RoundRecord.Status.REVIEWED,
                "intent": "Consolidar a rodada como unidade operacional minima.",
                "next_gate": "Promover para aplicacao navegavel",
                "spec_packet_path": "aplicacao/rounds/round-001/spec_packet.md",
                "execution_plan_path": "aplicacao/rounds/round-001/execution_plan.md",
                "evidence_path": "aplicacao/rounds/round-001/evidence.json",
                "feedback_path": "aplicacao/rounds/round-001/feedback.md",
            },
        )
        RoundRecord.objects.get_or_create(
            project=project,
            identifier="round-002",
            defaults={
                "title": "Mapa institucional e versao 2 candidata",
                "status": RoundRecord.Status.PROMOTED,
                "intent": "Incorporar visualizacao territorial da rede mobilizada.",
                "next_gate": "Submeter a leitura interna da equipe",
                "spec_packet_path": "aplicacao/rounds/round-002/spec_packet.md",
                "execution_plan_path": "aplicacao/rounds/round-002/execution_plan.md",
                "evidence_path": "aplicacao/rounds/round-002/evidence.json",
                "feedback_path": "aplicacao/rounds/round-002/feedback.md",
            },
        )

        label = "criado" if created else "atualizado"
        self.stdout.write(self.style.SUCCESS(f"Projeto de demonstracao {label}: {project.title}"))
