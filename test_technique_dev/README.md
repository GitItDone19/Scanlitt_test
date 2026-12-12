# Football tournament manager

Full-stack technical test for Scanlitt, built with Django 4.2, Django REST Framework and Bootstrap 5.

The app lets you create teams and players, record matches, and see the standings.
Everything can be done from the web pages or from the REST API.

## Features

- **Teams**: name (50 characters max) and city
- **Players**: name and position (Gardien, Défenseur, Milieu, Attaquant), linked to one team
- **11 players maximum** per team (checked in the `Equipe` model, so it works in the forms and in the API)
- **Matches** between two teams with the goals of each team
  - a team cannot play against itself
  - two teams can only play each other once
- **Standings**: 3 points for a win, 1 for a draw, 0 for a loss, sorted by points then goals scored
- **Search** for players by name, team or position
- **32 unit tests**

## Project structure

```
test_technique_dev/
├── config/              project settings and main URLs
├── tournoi/             the application
│   ├── models.py        Equipe, Joueur, Match and the points logic
│   ├── forms.py         Django forms used by the web pages
│   ├── serializers.py   DRF serializers used by the API
│   ├── views.py         web pages and API views
│   ├── urls.py          page routes and API routes
│   ├── admin.py         Django admin
│   ├── tests.py         unit tests
│   ├── migrations/      database tables
│   └── templates/       HTML pages (Bootstrap 5)
├── manage.py
├── requirements.txt
└── README.md
```

## Installation

Python 3.9 to 3.12.

Linux / macOS:

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

Windows (PowerShell):

```powershell
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

The database is SQLite: the file `db.sqlite3` is created by `migrate`.

## Run

```bash
python manage.py runserver
```

Then open http://127.0.0.1:8000

| Page | URL |
|---|---|
| Teams | `/equipes/` |
| Players | `/joueurs/` |
| Matches | `/matchs/` |
| Standings | `/classement/` |
| API (browsable) | `/api/` |

## Tests

```bash
python manage.py test
```

## API

| Method | URL | What it does |
|---|---|---|
| GET, POST | `/api/equipes/` | list or create teams (`?search=` on name and city) |
| GET, PUT, PATCH, DELETE | `/api/equipes/<id>/` | read, edit or delete a team |
| GET | `/api/equipes/<id>/joueurs/` | players of a team |
| GET | `/api/equipes/classement/` | standings |
| GET, POST | `/api/joueurs/` | list or create players (`?search=`, `?poste=`, `?equipe=`) |
| GET, PUT, PATCH, DELETE | `/api/joueurs/<id>/` | read, edit or delete a player |
| GET, POST | `/api/matchs/` | list or create matches |
| GET, PUT, PATCH, DELETE | `/api/matchs/<id>/` | read, edit or delete a match |

Example: create a player

```bash
curl -X POST http://127.0.0.1:8000/api/joueurs/ \
  -H "Content-Type: application/json" \
  -d '{"nom": "Dante", "poste": "Défenseur", "equipe": 1}'
```

Points, goals scored and goals received are read-only in the API: they are recalculated
automatically every time a match is created, edited or deleted.
