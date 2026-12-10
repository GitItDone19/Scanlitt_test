from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("equipes", views.EquipeViewSet, basename="equipe")
router.register("joueurs", views.JoueurViewSet, basename="joueur")
router.register("matchs", views.MatchViewSet, basename="match")

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="equipes"), name="accueil"),
    path("equipes/", views.page_equipes, name="equipes"),
    path("joueurs/", views.page_joueurs, name="joueurs"),
    path("matchs/", views.page_matchs, name="matchs"),
    path("classement/", views.page_classement, name="classement"),
    path("api/", include(router.urls)),
]
