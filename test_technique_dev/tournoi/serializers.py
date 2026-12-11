from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Equipe, Joueur, Match


def valider_avec_le_modele(serializer, model, data):
    objet = serializer.instance or model()
    for champ, valeur in data.items():
        setattr(objet, champ, valeur)
    try:
        objet.clean()
    except DjangoValidationError as erreur:
        raise serializers.ValidationError(erreur.messages)
    return data


class EquipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipe
        fields = ["id", "nom", "ville", "points", "buts_marques", "buts_recus"]
        read_only_fields = ["points", "buts_marques", "buts_recus"]


class JoueurSerializer(serializers.ModelSerializer):
    equipe_nom = serializers.CharField(source="equipe.nom", read_only=True)

    class Meta:
        model = Joueur
        fields = ["id", "nom", "poste", "equipe", "equipe_nom"]

    def validate(self, data):
        return valider_avec_le_modele(self, Joueur, data)


class MatchSerializer(serializers.ModelSerializer):
    equipe_domicile_nom = serializers.CharField(source="equipe_domicile.nom", read_only=True)
    equipe_exterieur_nom = serializers.CharField(source="equipe_exterieur.nom", read_only=True)

    class Meta:
        model = Match
        fields = [
            "id",
            "equipe_domicile",
            "equipe_domicile_nom",
            "buts_domicile",
            "buts_exterieur",
            "equipe_exterieur",
            "equipe_exterieur_nom",
        ]

    def validate(self, data):
        return valider_avec_le_modele(self, Match, data)
