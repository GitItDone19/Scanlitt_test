from django import forms

from .models import Equipe, Joueur, Match


class BootstrapForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class EquipeForm(BootstrapForm):
    class Meta:
        model = Equipe
        fields = ["nom", "ville"]


class JoueurForm(BootstrapForm):
    class Meta:
        model = Joueur
        fields = ["nom", "poste", "equipe"]


class MatchForm(BootstrapForm):
    class Meta:
        model = Match
        fields = ["equipe_domicile", "buts_domicile", "buts_exterieur", "equipe_exterieur"]
