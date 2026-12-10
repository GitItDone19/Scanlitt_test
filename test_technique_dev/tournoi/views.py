from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .forms import EquipeForm, JoueurForm, MatchForm
from .models import Equipe, Joueur, Match, equipes_classees, mettre_a_jour_classement
from .serializers import EquipeSerializer, JoueurSerializer, MatchSerializer


def page_equipes(request):
    form = EquipeForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Équipe créée.")
        return redirect("equipes")
    equipes = Equipe.objects.annotate(nombre_joueurs=Count("joueurs"))
    return render(request, "tournoi/equipes.html", {"form": form, "equipes": equipes})


def page_joueurs(request):
    form = JoueurForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Joueur ajouté.")
        return redirect("joueurs")

    joueurs = Joueur.objects.select_related("equipe")
    recherche = request.GET.get("q", "")
    poste = request.GET.get("poste", "")
    if recherche:
        joueurs = joueurs.filter(Q(nom__icontains=recherche) | Q(equipe__nom__icontains=recherche))
    if poste:
        joueurs = joueurs.filter(poste=poste)

    return render(request, "tournoi/joueurs.html", {
        "form": form,
        "joueurs": joueurs,
        "postes": Joueur.Poste.choices,
        "recherche": recherche,
        "poste": poste,
    })


def page_matchs(request):
    form = MatchForm(request.POST or None)
    if form.is_valid():
        form.save()
        mettre_a_jour_classement()
        messages.success(request, "Match enregistré.")
        return redirect("matchs")
    matchs = Match.objects.select_related("equipe_domicile", "equipe_exterieur")
    return render(request, "tournoi/matchs.html", {"form": form, "matchs": matchs})


def page_classement(request):
    return render(request, "tournoi/classement.html", {"equipes": equipes_classees()})


class EquipeViewSet(viewsets.ModelViewSet):
    serializer_class = EquipeSerializer

    def get_queryset(self):
        equipes = Equipe.objects.all()
        recherche = self.request.query_params.get("search")
        if recherche:
            equipes = equipes.filter(Q(nom__icontains=recherche) | Q(ville__icontains=recherche))
        return equipes

    def perform_destroy(self, instance):
        instance.delete()
        mettre_a_jour_classement()

    @action(detail=True)
    def joueurs(self, request, pk=None):
        equipe = self.get_object()
        return Response(JoueurSerializer(equipe.joueurs.all(), many=True).data)

    @action(detail=False)
    def classement(self, request):
        return Response(EquipeSerializer(equipes_classees(), many=True).data)


class JoueurViewSet(viewsets.ModelViewSet):
    serializer_class = JoueurSerializer

    def get_queryset(self):
        joueurs = Joueur.objects.select_related("equipe")
        recherche = self.request.query_params.get("search")
        poste = self.request.query_params.get("poste")
        equipe = self.request.query_params.get("equipe")
        if recherche:
            joueurs = joueurs.filter(nom__icontains=recherche)
        if poste:
            joueurs = joueurs.filter(poste=poste)
        if equipe:
            joueurs = joueurs.filter(equipe=equipe)
        return joueurs


class MatchViewSet(viewsets.ModelViewSet):
    queryset = Match.objects.select_related("equipe_domicile", "equipe_exterieur")
    serializer_class = MatchSerializer

    def perform_create(self, serializer):
        serializer.save()
        mettre_a_jour_classement()

    def perform_update(self, serializer):
        serializer.save()
        mettre_a_jour_classement()

    def perform_destroy(self, instance):
        instance.delete()
        mettre_a_jour_classement()
