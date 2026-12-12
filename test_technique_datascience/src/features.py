from collections import defaultdict, deque

import pandas as pd

LAST_MATCHES = 10
START_ELO = 1500
ELO_SPEED = 20
HOME_ADVANTAGE = 100

NUMERIC_FEATURES = [
    "home_wins", "home_draws", "home_losses", "home_scored_avg", "home_conceded_avg", "home_elo",
    "away_wins", "away_draws", "away_losses", "away_scored_avg", "away_conceded_avg", "away_elo",
    "elo_diff", "neutral",
]
CATEGORICAL_FEATURES = ["tournament_type"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def tournament_type(name):
    if name == "Friendly":
        return "Friendly"
    if name == "FIFA World Cup":
        return "World Cup"
    if "qualification" in name:
        return "Qualification"
    return "Other competition"


def team_form(last_matches):
    if len(last_matches) == 0:
        return 0, 0, 0, 0.0, 0.0
    scored = [goals_for for goals_for, goals_against in last_matches]
    conceded = [goals_against for goals_for, goals_against in last_matches]
    wins = sum(1 for s, c in zip(scored, conceded) if s > c)
    draws = sum(1 for s, c in zip(scored, conceded) if s == c)
    losses = len(last_matches) - wins - draws
    return wins, draws, losses, sum(scored) / len(scored), sum(conceded) / len(conceded)


def new_elo(home_elo, away_elo, home_score, away_score, neutral):
    bonus = 0 if neutral else HOME_ADVANTAGE
    home_expected = 1 / (1 + 10 ** ((away_elo - home_elo - bonus) / 400))
    if home_score > away_score:
        home_real = 1
    elif home_score == away_score:
        home_real = 0.5
    else:
        home_real = 0
    change = ELO_SPEED * (home_real - home_expected)
    return home_elo + change, away_elo - change


def new_team_states():
    history = defaultdict(lambda: deque(maxlen=LAST_MATCHES))
    elo = defaultdict(lambda: START_ELO)
    return history, elo


def match_features(home, away, tournament, history, elo):
    home_form = team_form(history[home])
    away_form = team_form(history[away])
    return {
        "home_wins": home_form[0],
        "home_draws": home_form[1],
        "home_losses": home_form[2],
        "home_scored_avg": home_form[3],
        "home_conceded_avg": home_form[4],
        "home_elo": elo[home],
        "away_wins": away_form[0],
        "away_draws": away_form[1],
        "away_losses": away_form[2],
        "away_scored_avg": away_form[3],
        "away_conceded_avg": away_form[4],
        "away_elo": elo[away],
        "elo_diff": elo[home] - elo[away],
        "tournament_type": tournament_type(tournament),
    }


def update_team_states(match, history, elo):
    home, away = match.home_team, match.away_team
    history[home].append((match.home_score, match.away_score))
    history[away].append((match.away_score, match.home_score))
    elo[home], elo[away] = new_elo(elo[home], elo[away], match.home_score, match.away_score, match.neutral)


def final_team_states(df):
    history, elo = new_team_states()
    for match in df.itertuples():
        update_team_states(match, history, elo)
    return history, elo


def build_features(df):
    history, elo = new_team_states()
    rows = []

    for match in df.itertuples():
        rows.append(match_features(match.home_team, match.away_team, match.tournament, history, elo))
        update_team_states(match, history, elo)

    features = pd.DataFrame(rows, index=df.index)
    df = pd.concat([df, features], axis=1)
    df["neutral"] = df["neutral"].astype(int)
    return df
