from .authz import can_access_admin, can_manage_governance, can_manage_projects, can_view_portfolio


def portfolio_permissions(request):
    user = getattr(request, "user", None)
    return {
        "portfolio_permissions": {
            "can_view_portfolio": can_view_portfolio(user),
            "can_manage_projects": can_manage_projects(user),
            "can_manage_governance": can_manage_governance(user),
            "can_access_admin": can_access_admin(user),
        }
    }
