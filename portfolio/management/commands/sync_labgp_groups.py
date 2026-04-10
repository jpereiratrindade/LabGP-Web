from django.core.management.base import BaseCommand

from portfolio.authz import PORTFOLIO_GROUPS, sync_portfolio_groups


class Command(BaseCommand):
    help = "Cria ou atualiza os grupos padrao de acesso do LabGP-Web."

    def handle(self, *args, **options):
        created_groups = sync_portfolio_groups()
        if created_groups:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Grupos criados: {', '.join(created_groups)}"
                )
            )
        else:
            self.stdout.write("Grupos ja existentes. Permissoes atualizadas.")

        self.stdout.write(
            "Perfis disponiveis: " + ", ".join(PORTFOLIO_GROUPS)
        )
