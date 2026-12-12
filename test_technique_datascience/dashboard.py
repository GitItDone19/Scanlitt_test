import os

import numpy as np
import pandas as pd
import streamlit as st

from src.database import QUERIES, run_query, save_matches
from src.predict import MatchPredictor
from src.preprocessing import prepare_results

DATA_PATH = "data/results.csv"
DATABASE_PATH = "data/football.db"
MODEL_PATH = "models/best_model.joblib"
TOURNAMENTS = ["Friendly", "FIFA World Cup", "FIFA World Cup qualification", "UEFA Euro", "Copa América", "African Cup of Nations"]


@st.cache_data
def load_matches():
    return prepare_results(DATA_PATH)


@st.cache_resource
def load_predictor():
    return MatchPredictor(DATA_PATH, MODEL_PATH)


def team_matches(matches, team):
    home = matches[matches["home_team"] == team]
    away = matches[matches["away_team"] == team]
    games = pd.concat([
        pd.DataFrame({
            "date": home["date"],
            "opponent": home["away_team"],
            "scored": home["home_score"],
            "conceded": home["away_score"],
            "tournament": home["tournament"],
        }),
        pd.DataFrame({
            "date": away["date"],
            "opponent": away["home_team"],
            "scored": away["away_score"],
            "conceded": away["home_score"],
            "tournament": away["tournament"],
        }),
    ]).sort_values("date")
    games["outcome"] = np.select(
        [games["scored"] > games["conceded"], games["scored"] == games["conceded"]],
        ["Win", "Draw"],
        "Loss",
    )
    games["year"] = games["date"].dt.year
    return games


def team_summary(games):
    played = len(games)
    wins = (games["outcome"] == "Win").sum()
    return {
        "matches": played,
        "wins": wins,
        "draws": (games["outcome"] == "Draw").sum(),
        "losses": (games["outcome"] == "Loss").sum(),
        "win %": round(100 * wins / played, 1) if played else 0,
        "goals scored per match": round(games["scored"].mean(), 2) if played else 0,
        "goals conceded per match": round(games["conceded"].mean(), 2) if played else 0,
    }


def show_team_tab(matches, teams):
    team = st.selectbox("Team", teams, index=teams.index("France"))
    games = team_matches(matches, team)
    first, last = int(games["year"].min()), int(games["year"].max())
    if first < last:
        first, last = st.slider("Years", first, last, (first, last))
    games = games[games["year"].between(first, last)]

    if games.empty:
        st.info("No matches for this team in these years.")
        return

    summary = team_summary(games)
    columns = st.columns(5)
    for column, key in zip(columns, ["matches", "wins", "draws", "losses", "win %"]):
        column.metric(key.capitalize(), summary[key])

    left, right = st.columns(2)
    left.subheader("Average goals per match each year")
    left.line_chart(games.groupby("year")[["scored", "conceded"]].mean())
    right.subheader("Results")
    right.bar_chart(games["outcome"].value_counts().reindex(["Win", "Draw", "Loss"], fill_value=0), sort=False)

    st.subheader("Last 10 matches")
    last_games = games.tail(10).iloc[::-1]
    last_games = last_games.assign(date=last_games["date"].dt.date)
    st.dataframe(last_games[["date", "opponent", "scored", "conceded", "outcome", "tournament"]], hide_index=True)


def show_compare_tab(matches, teams):
    chosen = st.multiselect("Teams to compare", teams, default=["Brazil", "Argentina", "France", "Germany"])
    if len(chosen) < 2:
        st.info("Choose at least two teams.")
        return

    games_by_team = {team: team_matches(matches, team) for team in chosen}
    summaries = pd.DataFrame({team: team_summary(games) for team, games in games_by_team.items()}).T
    st.dataframe(summaries)

    st.subheader("Win percentage per decade")
    win_rates = pd.DataFrame({
        team: games.groupby(games["year"] // 10 * 10)["outcome"].apply(lambda outcomes: 100 * (outcomes == "Win").mean())
        for team, games in games_by_team.items()
    })
    st.line_chart(win_rates)

    st.subheader("Average goals scored per match")
    st.bar_chart(summaries["goals scored per match"])


def show_predict_tab(teams):
    predictor = load_predictor()
    left, right = st.columns(2)
    home = left.selectbox("Home team", teams, index=teams.index("France"))
    away = right.selectbox("Away team", teams, index=teams.index("Brazil"))
    tournament = st.selectbox("Competition", TOURNAMENTS)
    neutral = st.checkbox("Neutral ground")

    try:
        probabilities = predictor.predict(home, away, tournament, neutral)
    except ValueError as error:
        st.error(str(error))
        return

    labels = {"home_win": f"{home} wins", "draw": "Draw", "away_win": f"{away} wins"}
    columns = st.columns(3)
    for column, (key, label) in zip(columns, labels.items()):
        column.metric(label, f"{probabilities[key]:.0%}")
    st.bar_chart(pd.Series({labels[key]: value for key, value in probabilities.items()}), sort=False)


def show_sql_tab(matches):
    if not os.path.exists(DATABASE_PATH):
        save_matches(matches, DATABASE_PATH)
    for title, sql in QUERIES.items():
        with st.expander(title):
            st.code(sql.strip(), language="sql")
            st.dataframe(run_query(sql, DATABASE_PATH), hide_index=True)


st.set_page_config(page_title="International football results", layout="wide")
st.title("International football results")

matches = load_matches()
teams = sorted(set(matches["home_team"]) | set(matches["away_team"]))
team_tab, compare_tab, predict_tab, sql_tab = st.tabs(["Team statistics", "Compare teams", "Predict a match", "SQL queries"])

with team_tab:
    show_team_tab(matches, teams)
with compare_tab:
    show_compare_tab(matches, teams)
with predict_tab:
    show_predict_tab(teams)
with sql_tab:
    show_sql_tab(matches)
