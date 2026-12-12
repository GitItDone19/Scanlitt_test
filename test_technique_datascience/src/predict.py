import pandas as pd

from src.features import FEATURES, final_team_states, match_features
from src.models import load_model
from src.preprocessing import prepare_results


class MatchPredictor:
    def __init__(self, data_path, model_path):
        matches = prepare_results(data_path)
        self.model = load_model(model_path)
        self.teams = sorted(set(matches["home_team"]) | set(matches["away_team"]))
        self.history, self.elo = final_team_states(matches)

    def predict(self, home_team, away_team, tournament="Friendly", neutral=False):
        for team in (home_team, away_team):
            if team not in self.teams:
                raise ValueError(f"Unknown team: {team}")
        if home_team == away_team:
            raise ValueError("A team cannot play against itself.")

        row = match_features(home_team, away_team, tournament, self.history, self.elo)
        row["neutral"] = int(neutral)
        probabilities = self.model.predict_proba(pd.DataFrame([row])[FEATURES])[0]
        by_class = dict(zip(self.model.classes_, probabilities))

        return {
            "home_win": round(float(by_class["H"]), 3),
            "draw": round(float(by_class["D"]), 3),
            "away_win": round(float(by_class["A"]), 3),
        }
