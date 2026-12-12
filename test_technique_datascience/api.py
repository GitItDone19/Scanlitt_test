from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.predict import MatchPredictor

DATA_PATH = "data/results.csv"
MODEL_PATH = "models/best_model.joblib"

app = FastAPI(title="Football match prediction API")
predictor = MatchPredictor(DATA_PATH, MODEL_PATH)


class Match(BaseModel):
    home_team: str
    away_team: str
    tournament: str = "Friendly"
    neutral: bool = False


@app.get("/teams")
def list_teams():
    return predictor.teams


@app.post("/predict")
def predict(match: Match):
    try:
        probabilities = predictor.predict(match.home_team, match.away_team, match.tournament, match.neutral)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    return {**match.model_dump(), "probabilities": probabilities}
