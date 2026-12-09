import pandas as pd


def load_results(path):
    return pd.read_csv(path)


def clean_results(df):
    df = df.copy()
    df = df.dropna(subset=["home_score", "away_score"])
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset=["date", "home_team", "away_team"], keep=False)
    df["date"] = pd.to_datetime(df["date"])
    df["home_score"] = df["home_score"].astype(int)
    df["away_score"] = df["away_score"].astype(int)
    df["neutral"] = df["neutral"].astype(bool)
    df = df.sort_values("date").reset_index(drop=True)
    return df


def add_result_columns(df):
    df = df.copy()
    df["result"] = "D"
    df.loc[df["home_score"] > df["away_score"], "result"] = "H"
    df.loc[df["home_score"] < df["away_score"], "result"] = "A"
    df["total_goals"] = df["home_score"] + df["away_score"]
    return df


def prepare_results(path):
    df = load_results(path)
    df = clean_results(df)
    df = add_result_columns(df)
    return df
