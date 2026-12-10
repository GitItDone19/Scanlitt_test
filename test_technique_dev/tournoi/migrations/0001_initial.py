from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Equipe",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("nom", models.CharField(max_length=50, unique=True)),
                ("ville", models.CharField(max_length=100)),
                ("points", models.PositiveIntegerField(default=0)),
                (
                    "buts_marques",
                    models.PositiveIntegerField(default=0, verbose_name="buts marqués"),
                ),
                (
                    "buts_recus",
                    models.PositiveIntegerField(default=0, verbose_name="buts reçus"),
                ),
            ],
            options={"verbose_name": "équipe", "ordering": ["nom"],},
        ),
        migrations.CreateModel(
            name="Match",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "buts_domicile",
                    models.PositiveIntegerField(
                        default=0, verbose_name="buts à domicile"
                    ),
                ),
                (
                    "buts_exterieur",
                    models.PositiveIntegerField(
                        default=0, verbose_name="buts à l'extérieur"
                    ),
                ),
                (
                    "equipe_domicile",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="matchs_domicile",
                        to="tournoi.equipe",
                        verbose_name="équipe à domicile",
                    ),
                ),
                (
                    "equipe_exterieur",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="matchs_exterieur",
                        to="tournoi.equipe",
                        verbose_name="équipe à l'extérieur",
                    ),
                ),
            ],
            options={"verbose_name_plural": "matchs", "ordering": ["-id"],},
        ),
        migrations.CreateModel(
            name="Joueur",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("nom", models.CharField(max_length=100)),
                (
                    "poste",
                    models.CharField(
                        choices=[
                            ("Gardien", "Gardien"),
                            ("Défenseur", "Défenseur"),
                            ("Milieu", "Milieu"),
                            ("Attaquant", "Attaquant"),
                        ],
                        max_length=20,
                    ),
                ),
                (
                    "equipe",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="joueurs",
                        to="tournoi.equipe",
                        verbose_name="équipe",
                    ),
                ),
            ],
            options={"ordering": ["nom"],},
        ),
    ]
