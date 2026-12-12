from src.database import QUERIES, run_query, save_matches
from src.evaluation import compare_models
from src.features import build_features
from src.models import PARAM_GRIDS, make_models, save_model, split_by_date, train_models, tune_model
from src.preprocessing import prepare_results

DATA_PATH = "data/results.csv"
DATABASE_PATH = "data/football.db"
MODEL_PATH = "models/best_model.joblib"


def main():
    print("1. Cleaning the data")
    matches = prepare_results(DATA_PATH)
    save_matches(matches, DATABASE_PATH)
    print(f"   {len(matches)} matches saved in {DATABASE_PATH}")

    print("2. Building the features")
    X_train, y_train, X_test, y_test = split_by_date(build_features(matches))

    print("3. Training the models")
    models = train_models(make_models(), X_train, y_train)
    before = compare_models(models, X_test, y_test)

    print("4. Tuning the models")
    tuned_models = {}
    for name, model in models.items():
        tuned_models[name], best_params = tune_model(model, PARAM_GRIDS[name], X_train, y_train)
        print(f"   {name}: {best_params}")
    after = compare_models(tuned_models, X_test, y_test)

    print("5. Evaluation on the test set")
    print("Before tuning:")
    print(before)
    print("After tuning:")
    print(after)

    best_name = after["f1"].idxmax()
    save_model(tuned_models[best_name], MODEL_PATH)
    print(f"6. Best model: {best_name}, saved in {MODEL_PATH}")

    for title, sql in QUERIES.items():
        print(f"\n{title}")
        print(run_query(sql, DATABASE_PATH).to_string(index=False))


if __name__ == "__main__":
    main()
