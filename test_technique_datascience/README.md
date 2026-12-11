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
│   └── evaluation.py             scores, confusion matrix, feature importance
├── models/
│   └── best_model.joblib         the best trained model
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

## Run

```bash
jupyter notebook
```

Open the notebooks in the `notebooks/` folder and run them in order (01 to 04).
Each notebook already contains its results and charts, so they can also be read without running them.

The 4th notebook takes about 2 minutes (hyperparameter search) and saves the model in `models/best_model.joblib`.

To reuse the saved model without training again:

```python
from src.models import load_model

model = load_model("models/best_model.joblib")
```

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
