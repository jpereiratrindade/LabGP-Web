from django.urls import path

from . import views

app_name = "portfolio"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("projects/new/", views.ProjectCreateView.as_view(), name="project_create"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("projects/<slug:slug>/edit/", views.ProjectUpdateView.as_view(), name="project_update"),
    path("projects/<slug:slug>/team/new/", views.ProjectMembershipCreateView.as_view(), name="project_membership_create"),
    path("projects/<slug:slug>/team/<int:pk>/edit/", views.ProjectMembershipUpdateView.as_view(), name="project_membership_update"),
    path("projects/<slug:slug>/team/<int:pk>/remove/", views.ProjectMembershipDeleteView.as_view(), name="project_membership_delete"),
    path("projects/<slug:slug>/governance/new/", views.GovernanceProfileCreateView.as_view(), name="governance_create"),
    path("projects/<slug:slug>/governance/edit/", views.GovernanceProfileUpdateView.as_view(), name="governance_update"),
    path("projects/<slug:slug>/adrs/new/", views.AdrCreateView.as_view(), name="adr_create"),
    path("projects/<slug:slug>/adrs/<int:pk>/edit/", views.AdrUpdateView.as_view(), name="adr_update"),
    path("projects/<slug:slug>/dai/new/", views.DaiCreateView.as_view(), name="dai_create"),
    path("projects/<slug:slug>/dai/<int:pk>/edit/", views.DaiUpdateView.as_view(), name="dai_update"),
    path("projects/<slug:slug>/rounds/new/", views.RoundCreateView.as_view(), name="round_create"),
    path("projects/<slug:slug>/rounds/<int:pk>/edit/", views.RoundUpdateView.as_view(), name="round_update"),
]
