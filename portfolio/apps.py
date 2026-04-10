from django.apps import AppConfig
from django.db.models.signals import post_migrate


class PortfolioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portfolio'

    def ready(self):
        from .authz import sync_portfolio_groups

        def _sync_groups_after_migrate(**kwargs):
            sync_portfolio_groups()

        post_migrate.connect(
            _sync_groups_after_migrate,
            sender=self,
            dispatch_uid="portfolio.sync_portfolio_groups",
            weak=False,
        )
