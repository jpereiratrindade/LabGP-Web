from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from .models import (
    AdrRecord,
    DaiEntry,
    ProjectGovernanceProfile,
    ProjectMembership,
    ResearchProject,
    RoundRecord,
)


GROUP_ADMINISTRADORES = "Administradores"
GROUP_GOVERNANCA = "Governanca"
GROUP_COORDENADORES = "Coordenadores"
GROUP_LEITURA = "Leitura"

PORTFOLIO_GROUPS = (
    GROUP_ADMINISTRADORES,
    GROUP_GOVERNANCA,
    GROUP_COORDENADORES,
    GROUP_LEITURA,
)

PORTFOLIO_MODELS = (
    ResearchProject,
    ProjectGovernanceProfile,
    ProjectMembership,
    AdrRecord,
    DaiEntry,
    RoundRecord,
)


def _user_in_groups(user, group_names):
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=group_names).exists()


def can_view_portfolio(user):
    return _user_in_groups(user, PORTFOLIO_GROUPS)


def can_manage_projects(user):
    return _user_in_groups(user, (GROUP_ADMINISTRADORES, GROUP_COORDENADORES))


def can_manage_project(user, project):
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser or _user_in_groups(user, (GROUP_ADMINISTRADORES,)):
        return True
    if not _user_in_groups(user, (GROUP_COORDENADORES,)):
        return False
    if project.is_owned_by(user):
        return True
    return project.membership_role_for(user) in {
        ProjectMembership.Role.LEAD,
        ProjectMembership.Role.EDITOR,
    }


def can_manage_governance(user):
    return _user_in_groups(user, (GROUP_ADMINISTRADORES, GROUP_GOVERNANCA))


def can_access_admin(user):
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser:
        return True
    return user.is_staff and _user_in_groups(user, (GROUP_ADMINISTRADORES,))


def _permission_codenames(model, actions):
    model_name = model._meta.model_name
    return [f"{action}_{model_name}" for action in actions]


def sync_portfolio_groups():
    permission_map = {
        GROUP_LEITURA: {
            model: ["view"]
            for model in PORTFOLIO_MODELS
        },
        GROUP_COORDENADORES: {
            ResearchProject: ["view", "add", "change"],
            ProjectGovernanceProfile: ["view"],
            AdrRecord: ["view"],
            DaiEntry: ["view"],
            RoundRecord: ["view"],
        },
        GROUP_GOVERNANCA: {
            ResearchProject: ["view"],
            ProjectGovernanceProfile: ["view", "add", "change"],
            AdrRecord: ["view", "add", "change"],
            DaiEntry: ["view", "add", "change"],
            RoundRecord: ["view", "add", "change"],
        },
        GROUP_ADMINISTRADORES: {
            model: ["view", "add", "change", "delete"]
            for model in PORTFOLIO_MODELS
        },
    }

    created_groups = []
    for group_name, model_actions in permission_map.items():
        group, created = Group.objects.get_or_create(name=group_name)
        if created:
            created_groups.append(group_name)

        permissions = []
        for model, actions in model_actions.items():
            content_type = ContentType.objects.get_for_model(model)
            permissions.extend(
                Permission.objects.filter(
                    content_type=content_type,
                    codename__in=_permission_codenames(model, actions),
                )
            )
        group.permissions.set(permissions)

    return created_groups
