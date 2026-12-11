import joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.features import CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES

SPLIT_DATE = "2020-01-01"

PARAM_GRIDS = {
    "Logistic Regression": {
        "model__alpha": [0.1, 1, 10],
        "model__class_weight": [None, "balanced"],
    },
    "Random Forest": {
        "model__max_depth": [10, 20],
        "model__min_samples_leaf": [5, 20],
        "model__class_weight": [None, "balanced"],
    },
    "Gradient Boosting": {
        "model__learning_rate": [0.05, 0.1],
        "model__max_depth": [3, 6],
        "model__class_weight": [None, "balanced"],
    },
}


def split_by_date(df, split_date=SPLIT_DATE):
    train = df[df["date"] < split_date]
    test = df[df["date"] >= split_date]
    return train[FEATURES], train["result"], test[FEATURES], test["result"]


def make_preprocessor():
    return ColumnTransformer([
        ("numbers", StandardScaler(), NUMERIC_FEATURES),
        ("categories", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
    ])


def make_models():
    return {
        "Logistic Regression": Pipeline([
            ("prep", make_preprocessor()),
            ("model", LogisticRegression(max_iter=1000)),
        ]),
        "Random Forest": Pipeline([
            ("prep", make_preprocessor()),
            ("model", RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)),
        ]),
        "Gradient Boosting": Pipeline([
            ("prep", make_preprocessor()),
            ("model", HistGradientBoostingClassifier(random_state=42)),
        ]),
    }


def train_models(models, X_train, y_train):
    for model in models.values():
        model.fit(X_train, y_train)
    return models


def tune_model(model, param_grid, X_train, y_train):
    search = GridSearchCV(
        model,
        param_grid,
        cv=TimeSeriesSplit(n_splits=3),
        scoring="f1_macro",
    )
    search.fit(X_train, y_train)
    return search.best_estimator_, search.best_params_


def save_model(model, path):
    joblib.dump(model, path)


def load_model(path):
    return joblib.load(path)
