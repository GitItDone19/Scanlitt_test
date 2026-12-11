from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import resolve, reverse
from rest_framework.test import APITestCase

from . import views
from .forms import JoueurForm
from .models import Equipe, Joueur, Match, equipes_classees, mettre_a_jour_classement
from .serializers import EquipeSerializer, JoueurSerializer


def creer_equipe_complete(nom="Complète"):
    equipe = Equipe.objects.create(nom=nom, ville="Nice")
    for numero in range(Equipe.MAX_JOUEURS):
        Joueur.objects.create(nom=f"Joueur {numero}", poste=Joueur.Poste.MILIEU, equipe=equipe)
    return equipe


class RoutesTests(TestCase):
    def test_les_pages_pointent_vers_les_bonnes_vues(self):
        self.assertEqual(resolve(reverse("equipes")).func, views.page_equipes)
        self.assertEqual(resolve(reverse("joueurs")).func, views.page_joueurs)
        self.assertEqual(resolve(reverse("matchs")).func, views.page_matchs)
        self.assertEqual(resolve(reverse("classement")).func, views.page_classement)

    def test_les_routes_api(self):
        self.assertEqual(reverse("equipe-list"), "/api/equipes/")
        self.assertEqual(reverse("equipe-detail", args=[1]), "/api/equipes/1/")
        self.assertEqual(reverse("equipe-joueurs", args=[1]), "/api/equipes/1/joueurs/")
        self.assertEqual(reverse("equipe-classement"), "/api/equipes/classement/")
        self.assertEqual(reverse("joueur-list"), "/api/joueurs/")
        self.assertEqual(reverse("match-list"), "/api/matchs/")

    def test_les_pages_repondent(self):
        for nom in ["equipes", "joueurs", "matchs", "classement"]:
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200)

    def test_l_accueil_redirige_vers_les_equipes(self):
        self.assertRedirects(self.client.get("/"), reverse("equipes"))


class ModelesTests(TestCase):
    def setUp(self):
        self.equipe = Equipe.objects.create(nom="OGC Nice", ville="Nice")

    def test_equipe(self):
        self.assertEqual(str(self.equipe), "OGC Nice")
        self.assertEqual(self.equipe.points, 0)

    def test_nom_equipe_limite_a_50_caracteres(self):
        equipe = Equipe(nom="A" * 51, ville="Nice")
        with self.assertRaises(ValidationError):
            equipe.full_clean()

    def test_joueur_relie_a_son_equipe(self):
        joueur = Joueur.objects.create(nom="Dante", poste=Joueur.Poste.DEFENSEUR, equipe=self.equipe)
        self.assertEqual(joueur.equipe, self.equipe)
        self.assertIn(joueur, self.equipe.joueurs.all())

    def test_poste_doit_etre_dans_la_liste(self):
        joueur = Joueur(nom="Dante", poste="Arbitre", equipe=self.equipe)
        with self.assertRaises(ValidationError):
            joueur.full_clean()


class SerializersTests(TestCase):
    def setUp(self):
        self.equipe = Equipe.objects.create(nom="OGC Nice", ville="Nice")

    def test_equipe_serializer(self):
        data = EquipeSerializer(self.equipe).data
        self.assertEqual(data["nom"], "OGC Nice")
        self.assertEqual(data["ville"], "Nice")
        self.assertEqual(data["points"], 0)

    def test_equipe_serializer_refuse_un_nom_trop_long(self):
        serializer = EquipeSerializer(data={"nom": "A" * 51, "ville": "Nice"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("nom", serializer.errors)

    def test_joueur_serializer(self):
        joueur = Joueur.objects.create(nom="Dante", poste=Joueur.Poste.DEFENSEUR, equipe=self.equipe)
        data = JoueurSerializer(joueur).data
        self.assertEqual(data["equipe"], self.equipe.id)
        self.assertEqual(data["equipe_nom"], "OGC Nice")
        self.assertEqual(data["poste"], "Défenseur")

    def test_joueur_serializer_refuse_un_mauvais_poste(self):
        serializer = JoueurSerializer(data={"nom": "Dante", "poste": "Arbitre", "equipe": self.equipe.id})
        self.assertFalse(serializer.is_valid())
        self.assertIn("poste", serializer.errors)


class ApiTests(APITestCase):
    def setUp(self):
        self.equipe = Equipe.objects.create(nom="OGC Nice", ville="Nice")

    def test_creer_et_lister_les_equipes(self):
        reponse = self.client.post("/api/equipes/", {"nom": "AS Monaco", "ville": "Monaco"})
        self.assertEqual(reponse.status_code, 201)
        reponse = self.client.get("/api/equipes/")
        self.assertEqual(len(reponse.data), 2)

    def test_creer_un_joueur_dans_une_equipe(self):
        reponse = self.client.post("/api/joueurs/", {"nom": "Dante", "poste": "Défenseur", "equipe": self.equipe.id})
        self.assertEqual(reponse.status_code, 201)
        self.assertEqual(reponse.data["equipe_nom"], "OGC Nice")
        self.assertEqual(self.equipe.joueurs.count(), 1)

    def test_lister_les_joueurs_d_une_equipe(self):
        Joueur.objects.create(nom="Dante", poste=Joueur.Poste.DEFENSEUR, equipe=self.equipe)
        reponse = self.client.get(f"/api/equipes/{self.equipe.id}/joueurs/")
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.data[0]["nom"], "Dante")

    def test_filtrer_les_joueurs(self):
        Joueur.objects.create(nom="Dante", poste=Joueur.Poste.DEFENSEUR, equipe=self.equipe)
        Joueur.objects.create(nom="Bulka", poste=Joueur.Poste.GARDIEN, equipe=self.equipe)
        self.assertEqual(len(self.client.get("/api/joueurs/?poste=Gardien").data), 1)
        self.assertEqual(len(self.client.get("/api/joueurs/?search=dan").data), 1)
        self.assertEqual(len(self.client.get(f"/api/joueurs/?equipe={self.equipe.id}").data), 2)


class LimiteJoueursTests(APITestCase):
    def test_onze_joueurs_acceptes(self):
        equipe = creer_equipe_complete()
        self.assertEqual(equipe.joueurs.count(), 11)

    def test_douzieme_joueur_refuse_par_le_modele(self):
        equipe = creer_equipe_complete()
        joueur = Joueur(nom="Le 12e", poste=Joueur.Poste.ATTAQUANT, equipe=equipe)
        with self.assertRaises(ValidationError):
            joueur.full_clean()

    def test_douzieme_joueur_refuse_par_le_formulaire(self):
        equipe = creer_equipe_complete()
        form = JoueurForm(data={"nom": "Le 12e", "poste": "Attaquant", "equipe": equipe.id})
        self.assertFalse(form.is_valid())

    def test_douzieme_joueur_refuse_par_l_api(self):
        equipe = creer_equipe_complete()
        reponse = self.client.post("/api/joueurs/", {"nom": "Le 12e", "poste": "Attaquant", "equipe": equipe.id})
        self.assertEqual(reponse.status_code, 400)
        self.assertEqual(equipe.joueurs.count(), 11)

    def test_modifier_un_joueur_d_une_equipe_complete_reste_possible(self):
        equipe = creer_equipe_complete()
        joueur = equipe.joueurs.first()
        reponse = self.client.patch(f"/api/joueurs/{joueur.id}/", {"nom": "Nouveau nom"})
        self.assertEqual(reponse.status_code, 200)

    def test_transfert_vers_une_equipe_complete_refuse(self):
        equipe = creer_equipe_complete()
        autre = Equipe.objects.create(nom="Autre", ville="Lyon")
        joueur = Joueur.objects.create(nom="Transfert", poste=Joueur.Poste.MILIEU, equipe=autre)
        reponse = self.client.patch(f"/api/joueurs/{joueur.id}/", {"equipe": equipe.id})
        self.assertEqual(reponse.status_code, 400)


class MatchsEtClassementTests(APITestCase):
    def setUp(self):
        self.nice = Equipe.objects.create(nom="Nice", ville="Nice")
        self.monaco = Equipe.objects.create(nom="Monaco", ville="Monaco")
        self.marseille = Equipe.objects.create(nom="Marseille", ville="Marseille")

    def jouer(self, domicile, buts_domicile, buts_exterieur, exterieur):
        return self.client.post("/api/matchs/", {
            "equipe_domicile": domicile.id,
            "buts_domicile": buts_domicile,
            "buts_exterieur": buts_exterieur,
            "equipe_exterieur": exterieur.id,
        })

    def test_victoire_3_points_defaite_0_point(self):
        self.jouer(self.nice, 2, 1, self.monaco)
        self.nice.refresh_from_db()
        self.monaco.refresh_from_db()
        self.assertEqual((self.nice.points, self.nice.buts_marques, self.nice.buts_recus), (3, 2, 1))
        self.assertEqual((self.monaco.points, self.monaco.buts_marques, self.monaco.buts_recus), (0, 1, 2))

    def test_match_nul_1_point_chacun(self):
        self.jouer(self.nice, 1, 1, self.monaco)
        self.nice.refresh_from_db()
        self.monaco.refresh_from_db()
        self.assertEqual(self.nice.points, 1)
        self.assertEqual(self.monaco.points, 1)

    def test_une_equipe_ne_joue_pas_contre_elle_meme(self):
        reponse = self.jouer(self.nice, 1, 0, self.nice)
        self.assertEqual(reponse.status_code, 400)

    def test_deux_equipes_ne_se_rencontrent_qu_une_fois(self):
        self.assertEqual(self.jouer(self.nice, 1, 0, self.monaco).status_code, 201)
        self.assertEqual(self.jouer(self.nice, 2, 2, self.monaco).status_code, 400)
        self.assertEqual(self.jouer(self.monaco, 2, 2, self.nice).status_code, 400)
        self.assertEqual(Match.objects.count(), 1)

    def test_chaque_equipe_affronte_toutes_les_autres_une_seule_fois(self):
        self.jouer(self.nice, 1, 0, self.monaco)
        self.jouer(self.nice, 0, 0, self.marseille)
        self.jouer(self.monaco, 3, 1, self.marseille)
        for equipe in [self.nice, self.monaco, self.marseille]:
            nombre_de_matchs = equipe.matchs_domicile.count() + equipe.matchs_exterieur.count()
            self.assertEqual(nombre_de_matchs, 2)
        self.assertEqual(self.jouer(self.marseille, 1, 0, self.nice).status_code, 400)

    def test_classement_trie_par_points_puis_buts_marques(self):
        self.jouer(self.nice, 1, 0, self.monaco)
        self.jouer(self.marseille, 3, 0, self.monaco)
        self.jouer(self.nice, 2, 2, self.marseille)
        reponse = self.client.get("/api/equipes/classement/")
        noms = [equipe["nom"] for equipe in reponse.data]
        self.assertEqual(noms, ["Marseille", "Nice", "Monaco"])
        self.assertEqual(reponse.data[0]["points"], 4)
        self.assertEqual(reponse.data[1]["points"], 4)
        self.assertEqual(reponse.data[0]["buts_marques"], 5)

    def test_stats_recalculees_apres_modification_et_suppression(self):
        match_id = self.jouer(self.nice, 2, 0, self.monaco).data["id"]
        self.client.patch(f"/api/matchs/{match_id}/", {"buts_domicile": 0, "buts_exterieur": 1})
        self.nice.refresh_from_db()
        self.assertEqual(self.nice.points, 0)
        self.client.delete(f"/api/matchs/{match_id}/")
        self.nice.refresh_from_db()
        self.assertEqual((self.nice.points, self.nice.buts_marques, self.nice.buts_recus), (0, 0, 0))

    def test_page_classement_affiche_les_statistiques(self):
        self.jouer(self.nice, 4, 1, self.monaco)
        reponse = self.client.get(reverse("classement"))
        self.assertEqual(list(reponse.context["equipes"])[0], self.nice)
        self.assertContains(reponse, "<td class=\"fw-bold\">3</td>", html=True)

    def test_page_matchs_enregistre_un_match_et_met_a_jour_le_classement(self):
        self.client.post(reverse("matchs"), {
            "equipe_domicile": self.nice.id,
            "buts_domicile": 3,
            "buts_exterieur": 0,
            "equipe_exterieur": self.monaco.id,
        })
        self.assertEqual(equipes_classees().first(), self.nice)
        self.assertEqual(Equipe.objects.get(id=self.nice.id).points, 3)

    def test_mettre_a_jour_classement_sans_match(self):
        mettre_a_jour_classement()
        self.assertEqual(sum(equipe.points for equipe in Equipe.objects.all()), 0)
