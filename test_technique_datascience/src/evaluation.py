import matplotlib.pyplot as plt
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)

CLASSES = ["H", "D", "A"]


def get_scores(y_true, y_pred):
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, average="macro", zero_division=0),
        "recall": recall_score(y_true, y_pred, average="macro", zero_division=0),
        "f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
    }


def compare_models(models, X_test, y_test):
    scores = {name: get_scores(y_test, model.predict(X_test)) for name, model in models.items()}
    return pd.DataFrame(scores).T.round(3)


def show_class_report(model, X_test, y_test):
    print(classification_report(y_test, model.predict(X_test), labels=CLASSES, zero_division=0))


def plot_confusion_matrix(model, X_test, y_test, title):
    ConfusionMatrixDisplay.from_predictions(y_test, model.predict(X_test), labels=CLASSES, cmap="Blues")
    plt.title(title)
    plt.show()


def get_feature_importance(model, X_test, y_test):
    result = permutation_importance(
        model, X_test, y_test, scoring="f1_macro", n_repeats=5, random_state=42
    )
    importance = pd.Series(result.importances_mean, index=X_test.columns)
    return importance.sort_values(ascending=False)
