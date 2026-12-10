from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Equipe(models.Model):
    MAX_JOUEURS = 11

    nom = models.CharField(max_length=50, unique=True)
    ville = models.CharField(max_length=100)
    points = models.PositiveIntegerField(default=0)
    buts_marques = models.PositiveIntegerField("buts marqués", default=0)
    buts_recus = models.PositiveIntegerField("buts reçus", default=0)

    class Meta:
        ordering = ["nom"]
        verbose_name = "équipe"

    def __str__(self):
        return self.nom

    def verifier_limite_joueurs(self, joueur):
        autres_joueurs = self.joueurs.exclude(pk=joueur.pk)
        if autres_joueurs.count() >= self.MAX_JOUEURS:
            raise ValidationError(f"L'équipe {self.nom} a déjà {self.MAX_JOUEURS} joueurs.")

    def ajouter_resultat(self, marques, recus):
        self.buts_marques += marques
        self.buts_recus += recus
        if marques > recus:
            self.points += 3
        elif marques == recus:
            self.points += 1

    def mettre_a_jour_stats(self):
        self.points = 0
        self.buts_marques = 0
        self.buts_recus = 0
        for match in self.matchs_domicile.all():
            self.ajouter_resultat(match.buts_domicile, match.buts_exterieur)
        for match in self.matchs_exterieur.all():
            self.ajouter_resultat(match.buts_exterieur, match.buts_domicile)
        self.save()


class Joueur(models.Model):
    class Poste(models.TextChoices):
        GARDIEN = "Gardien"
        DEFENSEUR = "Défenseur", "Défenseur"
        MILIEU = "Milieu"
        ATTAQUANT = "Attaquant"

    nom = models.CharField(max_length=100)
    poste = models.CharField(max_length=20, choices=Poste.choices)
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name="joueurs", verbose_name="équipe")

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return f"{self.nom} ({self.poste})"

    def clean(self):
        if self.equipe_id:
            self.equipe.verifier_limite_joueurs(self)


class Match(models.Model):
    equipe_domicile = models.ForeignKey(
        Equipe, on_delete=models.CASCADE, related_name="matchs_domicile", verbose_name="équipe à domicile"
    )
    equipe_exterieur = models.ForeignKey(
        Equipe, on_delete=models.CASCADE, related_name="matchs_exterieur", verbose_name="équipe à l'extérieur"
    )
    buts_domicile = models.PositiveIntegerField("buts à domicile", default=0)
    buts_exterieur = models.PositiveIntegerField("buts à l'extérieur", default=0)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "matchs"

    def __str__(self):
        return f"{self.equipe_domicile} {self.buts_domicile} - {self.buts_exterieur} {self.equipe_exterieur}"

    def clean(self):
        if not self.equipe_domicile_id or not self.equipe_exterieur_id:
            return
        if self.equipe_domicile_id == self.equipe_exterieur_id:
            raise ValidationError("Une équipe ne peut pas jouer contre elle-même.")
        meme_affiche = Match.objects.filter(
            Q(equipe_domicile=self.equipe_domicile_id, equipe_exterieur=self.equipe_exterieur_id)
            | Q(equipe_domicile=self.equipe_exterieur_id, equipe_exterieur=self.equipe_domicile_id)
        ).exclude(pk=self.pk)
        if meme_affiche.exists():
            raise ValidationError("Ces deux équipes se sont déjà affrontées.")


def equipes_classees():
    return Equipe.objects.order_by("-points", "-buts_marques", "nom")


def mettre_a_jour_classement():
    for equipe in Equipe.objects.all():
        equipe.mettre_a_jour_stats()
