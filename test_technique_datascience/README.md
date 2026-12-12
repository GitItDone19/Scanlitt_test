# International football results: analysis and prediction

Data Science technical test for Scanlitt.

The project analyzes international football matches from 1872 to 2026 and trains a model
that predicts the result of a match: **H** (home win), **D** (draw) or **A** (away win).

Dataset: [International football results](https://www.kaggle.com/datasets/martj42/international-football-results-from-1872-to-2017) by Mart Jürisoo (CC0). Only `results.csv` is used.

## Project structure

```
test_technique_datascience/
├── data/                         CSV files from Kaggle
├── notebooks/
│   ├── 01_exploration.ipynb      step 1: import and explore the data
│   ├── 02_preprocessing.ipynb    step 2: clean the data, add result and total_goals
│   ├── 03_analysis.ipynb         step 3: statistics, charts and trends
│   └── 04_machine_learning.ipynb steps 4 and 5: features, models, evaluation, tuning
├── src/
│   ├── preprocessing.py          load and clean the data
│   ├── features.py               team form and Elo rating, from past matches only
│   ├── models.py                 date split, model pipelines, tuning, saving
│   ├── evaluation.py             scores, confusion matrix, feature importance
│   ├── predict.py                MatchPredictor class used by the API and dashboard
│   └── database.py               save matches to SQLite and run SQL queries
├── models/
│   └── best_model.joblib         the best trained model
├── tests/
│   └── test_project.py           unit tests (preprocessing, features, SQL, API)
├── pipeline.py                   automation: clean → features → train → evaluate → save
├── api.py                        FastAPI prediction service
├── dashboard.py                  Streamlit interactive dashboard
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation

Python 3.11 or newer.

Linux / macOS:

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
```

Then download the dataset from Kaggle and put `results.csv` in the `data/` folder.

## Run the notebooks

```bash
jupyter notebook
```

Open the notebooks in the `notebooks/` folder and run them in order (01 to 04).
Each notebook already contains its results and charts, so they can also be read without running them.

## Run the pipeline (automation)

The pipeline script cleans the data, trains and tunes all models, prints the results, saves the best model and runs all SQL queries:

```bash
python pipeline.py
```

It saves the cleaned data to `data/football.db` (SQLite) and the best model to `models/best_model.joblib`.

## Run the API

```bash
uvicorn api:app --reload
```

The API will be available at `http://localhost:8000`.

**List available teams:**

```
GET /teams
```

**Predict a match:**

```
POST /predict
Content-Type: application/json

{
  "home_team": "France",
  "away_team": "Brazil",
  "tournament": "FIFA World Cup",
  "neutral": false
}
```

Response:

```json
{
  "home_team": "France",
  "away_team": "Brazil",
  "tournament": "FIFA World Cup",
  "neutral": false,
  "probabilities": {
    "home_win": 0.312,
    "draw": 0.396,
    "away_win": 0.292
  }
}
```

Interactive docs: `http://localhost:8000/docs`

> **Note on draw probability:** the model uses balanced class weights during training to handle the fact that draws are less frequent than wins. This tends to slightly overestimate draw probability compared to real-world rates.

## Run the dashboard

```bash
streamlit run dashboard.py
```

The dashboard opens at `http://localhost:8501` and has 4 tabs:

- **Team statistics** — pick a team and a year range, see win/loss/draw charts and goals trend
- **Compare teams** — select multiple teams and compare their win rates and goals
- **Predict a match** — choose two teams and a competition, get win/draw/loss probabilities
- **SQL queries** — 4 pre-built queries on the SQLite database with results shown inline

## Run the tests

```bash
pytest tests/
```

9 tests covering: data cleaning, feature engineering, SQL queries and all API endpoints.

## Deploy with Docker

Build and start both services (API + dashboard):

```bash
docker compose up --build
```

- API: `http://localhost:8000`
- Dashboard: `http://localhost:8501`

Stop:

```bash
docker compose down
```

## SQL queries

The database (`data/football.db`) is created automatically by the pipeline or when opening the SQL tab in the dashboard.

| Query | Description |
|---|---|
| Teams with the most wins | Top teams by total number of wins |
| Average goals per match by decade | Goals trend across decades |
| Results on home ground and neutral ground | Win/draw/loss rates by venue type |
| Tournaments with the most goals per match | Competitions with 100+ matches, sorted by goals/match |

## How the prediction works

For each match, the features are computed **only from the matches played before it**:

- results of each team in its last 10 matches (wins, draws, losses)
- average goals scored and conceded in its last 10 matches
- an Elo rating: every team starts at 1500 and wins points when it wins, more points against a strong team
- the difference of Elo between the two teams
- neutral ground or not
- type of competition (Friendly, World Cup, Qualification, Other competition)

The data is split **by date**: training on matches before 2020, test on matches from 2020.
The final scores are never used as features, so there is no data leakage.

## Main results

| Model (tuned) | Accuracy | F1 (macro) |
|---|---|---|
| Always predict home win (baseline) | 0.477 | 0.215 |
| Logistic Regression | 0.562 | 0.520 |
| Random Forest | 0.566 | 0.523 |
| Gradient Boosting | 0.559 | 0.525 |

- The models are much better than the baseline.
- Draws are the hardest result to predict.
- The most useful feature is the Elo difference between the two teams.

All details and explanations are in the notebooks.
