import pandas as pd
import pytest
from fastapi.testclient import TestClient

from api import app
from src.database import QUERIES, run_query, save_matches
from src.features import build_features
from src.preprocessing import add_result_columns, clean_results

client = TestClient(app)


def small_matches():
    return pd.DataFrame({
        "date": ["2020-01-01", "2020-02-01", "2020-02-01", "2020-03-01", "2020-04-01"],
        "home_team": ["France", "Spain", "Spain", "France", "Italy"],
        "away_team": ["Spain", "Italy", "Italy", "Italy", "France"],
        "home_score": [2, 1, 1, None, 0],
        "away_score": [0, 1, 1, 3, 0],
        "tournament": ["Friendly", "UEFA Euro", "UEFA Euro", "Friendly", "FIFA World Cup qualification"],
        "city": ["Paris", "Madrid", "Madrid", "Paris", "Rome"],
        "country": ["France", "Spain", "Spain", "France", "Italy"],
        "neutral": [False, False, False, False, True],
    })


def test_cleaning_removes_missing_scores_and_duplicates():
    matches = clean_results(small_matches())
    assert len(matches) == 3
    assert matches["home_score"].dtype == int


def test_result_and_total_goals_columns():
    matches = add_result_columns(clean_results(small_matches()))
    assert list(matches["result"]) == ["H", "D", "D"]
    assert list(matches["total_goals"]) == [2, 2, 0]


def test_features_only_use_previous_matches():
    matches = build_features(add_result_columns(clean_results(small_matches())))
    first, last = matches.iloc[0], matches.iloc[-1]
    assert first["home_wins"] == 0 and first["away_losses"] == 0
    assert first["elo_diff"] == 0
    assert last["away_wins"] == 1
    assert last["away_scored_avg"] == 2.0


def test_sql_queries_run(tmp_path):
    path = tmp_path / "football.db"
    save_matches(add_result_columns(clean_results(small_matches())), path)
    results = {title: run_query(sql, path) for title, sql in QUERIES.items()}
    assert list(results["Teams with the most wins"]["team"]) == ["France"]
    assert results["Average goals per match by decade"]["matches"].sum() == 3


def test_api_lists_teams():
    response = client.get("/teams")
    assert response.status_code == 200
    assert "France" in response.json()


def test_api_returns_probabilities():
    response = client.post("/predict", json={"home_team": "France", "away_team": "Brazil", "tournament": "FIFA World Cup", "neutral": True})
    assert response.status_code == 200
    probabilities = response.json()["probabilities"]
    assert set(probabilities) == {"home_win", "draw", "away_win"}
    assert sum(probabilities.values()) == pytest.approx(1, abs=0.01)


def test_api_refuses_unknown_team():
    response = client.post("/predict", json={"home_team": "Atlantis", "away_team": "Brazil"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Unknown team: Atlantis"


def test_api_refuses_same_team():
    response = client.post("/predict", json={"home_team": "Brazil", "away_team": "Brazil"})
    assert response.status_code == 400


def test_api_refuses_missing_team():
    response = client.post("/predict", json={"home_team": "Brazil"})
    assert response.status_code == 422
