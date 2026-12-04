"""Build the demo web app (app/index.html).

Step 1 (about 1 minute, only when app/model.json is missing or with --retrain):
    Repeats sections 2 and 4 of 03_modeling.ipynb exactly (same inputs, same
    one-hot encoding, same LogisticRegression) and saves the fitted
    coefficients plus some route statistics to app/model.json.

Step 2 (instant): puts model.json and the figure PNGs inside app/template.html
    and writes app/index.html, a single file that runs fully offline.

Run from the project folder:
    .venv\\Scripts\\python app\\build_app.py            # build (train only if needed)
    .venv\\Scripts\\python app\\build_app.py --retrain  # force retraining
"""
import base64
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
MODEL_JSON = APP / "model.json"
DATA_DIR = ROOT / "data" / "clean"
FIG_DIR = ROOT / "figures"

CARRIER_NAMES = {"9E": "Endeavor", "AA": "American", "AS": "Alaska", "B6": "JetBlue", "DL": "Delta",
                 "F9": "Frontier", "G4": "Allegiant", "HA": "Hawaiian", "MQ": "Envoy", "NK": "Spirit",
                 "OH": "PSA", "OO": "SkyWest", "UA": "United", "WN": "Southwest", "YX": "Republic"}

FIGURES = [
    ("F1_late_by_month", "F1. Share of flights arriving late, by month"),
    ("F2_heatmap_hour_day", "F2. Late arrivals by departure hour and day"),
    ("F3_airlines", "F3. Airlines compared"),
    ("F4_causes_by_month", "F4. What causes the delays"),
    ("F5_carryover", "F5. Late departures carry over to late arrivals"),
    ("F6a_odds_ratios", "F6a. Odds ratios from the logistic regression"),
    ("F6b_confusion_matrices", "F6b. Confusion matrices"),
    ("F6c_model_comparison", "F6c. Model comparison and ROC curves"),
]


def train():
    import numpy as np
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score, recall_score, precision_score, f1_score, accuracy_score
    from sklearn.preprocessing import OneHotEncoder

    t0 = time.time()
    cols = ["flight_date", "carrier", "origin", "dest", "sched_dep_hour", "day_of_week", "season",
            "distance_mi", "arr_delayed_15", "cancelled", "diverted"]
    flights = pd.read_parquet(DATA_DIR / "flights.parquet", columns=cols)
    flights = flights[~flights["cancelled"] & ~flights["diverted"]].reset_index(drop=True)

    N_AIRPORTS = 30
    top_origins = flights["origin"].value_counts().head(N_AIRPORTS).index
    top_dests = flights["dest"].value_counts().head(N_AIRPORTS).index

    X = pd.DataFrame({
        "carrier": flights["carrier"].astype(str),
        "origin": flights["origin"].astype(str).where(flights["origin"].isin(top_origins), "Other"),
        "dest": flights["dest"].astype(str).where(flights["dest"].isin(top_dests), "Other"),
        "hour": flights["sched_dep_hour"].astype(int).astype(str).str.zfill(2),
        "day": flights["day_of_week"].astype(str),
        "season": flights["season"].astype(str),
        "distance_k": flights["distance_mi"].astype("float64") / 1000,
    })
    CAT_COLS = ["carrier", "origin", "dest", "hour", "day", "season"]
    for c in CAT_COLS:
        X[c] = X[c].astype("category")
    y = flights["arr_delayed_15"].astype(bool).to_numpy()

    is_train = (flights["flight_date"] < "2026-07-01").to_numpy()
    X_train, X_test = X[is_train], X[~is_train]
    y_train, y_test = y[is_train], y[~is_train]

    reference = {c: X_train[c].value_counts().idxmax() for c in CAT_COLS}
    reference["origin"] = "Other"
    reference["dest"] = "Other"
    categories = [sorted(X_train[c].cat.categories) for c in CAT_COLS]
    prep = ColumnTransformer([
        ("cat", OneHotEncoder(categories=categories, drop=[reference[c] for c in CAT_COLS],
                              handle_unknown="ignore"), CAT_COLS),
        ("num", "passthrough", ["distance_k"]),
    ])
    Xtr = prep.fit_transform(X_train)
    Xte = prep.transform(X_test)
    names = [n.replace("cat__", "").replace("num__", "") for n in prep.get_feature_names_out()]
    print(f"Encoded data ({time.time() - t0:.0f}s)")

    logreg = LogisticRegression(class_weight="balanced", max_iter=1000)
    logreg.fit(Xtr, y_train)
    prob = logreg.predict_proba(Xte)[:, 1]
    pred = prob >= 0.5
    metrics = {"accuracy": accuracy_score(y_test, pred), "recall": recall_score(y_test, pred),
               "precision": precision_score(y_test, pred), "f1": f1_score(y_test, pred),
               "roc_auc": roc_auc_score(y_test, prob)}
    print(f"Trained logistic regression ({time.time() - t0:.0f}s):",
          {k: round(v, 3) for k, v in metrics.items()})

    # coefficient for every category value (0 for the reference value)
    coef = dict(zip(names, logreg.coef_[0].tolist()))
    coefs = {c: {v: coef.get(f"{c}_{v}", 0.0) for v in cats} for c, cats in zip(CAT_COLS, categories)}

    # Route table: every origin-destination pair with at least MIN_FLIGHTS completed flights.
    # BTS publishes one fixed distance per airport pair (checked: no route has two values),
    # so the app uses that exact distance and never asks the user for one.
    MIN_FLIGHTS = 30
    rt = pd.DataFrame({"origin": flights["origin"].astype(str), "dest": flights["dest"].astype(str),
                       "carrier": flights["carrier"].astype(str), "dist": flights["distance_mi"],
                       "late": flights["arr_delayed_15"].astype(bool)})
    assert rt.groupby(["origin", "dest"])["dist"].nunique().max() == 1, "route with more than one distance"
    route = rt.groupby(["origin", "dest"]).agg(n=("late", "size"), late=("late", "mean"), dist=("dist", "first"))
    route = route[route["n"] >= MIN_FLIGHTS]
    rc = rt.groupby(["origin", "dest", "carrier"]).agg(n=("late", "size"), late=("late", "mean"))
    rc = rc[rc["n"] >= MIN_FLIGHTS]
    rc_by_route = {}
    for (o, d, c), r in rc.sort_values("n", ascending=False).iterrows():
        rc_by_route.setdefault((o, d), []).append([c, int(r["n"]), round(float(r["late"]), 3)])
    # routes["ATL-LGA"] = [distance_mi, flights, share_late, [[carrier, flights, share_late], ...]]
    routes = {f"{o}-{d}": [int(r["dist"]), int(r["n"]), round(float(r["late"]), 3), rc_by_route[(o, d)]]
              for (o, d), r in route.iterrows() if (o, d) in rc_by_route}

    airports = pd.read_parquet(DATA_DIR / "airports.parquet")
    city = dict(zip(airports["airport"].astype(str), airports["city"].astype(str)))
    deps = rt["origin"].value_counts()
    used = {k.split("-")[0] for k in routes} | {k.split("-")[1] for k in routes}
    # airports[code] = [city, completed departures in the data]
    airport_info = {a: [city.get(a, a), int(deps.get(a, 0))] for a in sorted(used)}

    return {
        "intercept": float(logreg.intercept_[0]),
        "coefs": coefs,
        "distance_coef": coef["distance_k"],
        "prior_shift": float(np.log(y_train.mean() / (1 - y_train.mean()))),
        "reference": reference,
        "top_origins": sorted(top_origins.astype(str)),
        "top_dests": sorted(top_dests.astype(str)),
        "airports": airport_info,
        "carrier_names": {c: CARRIER_NAMES.get(c, c) for c in categories[0]},
        "routes": routes,
        "n_train": int(len(y_train)), "n_test": int(len(y_test)),
        "late_train": float(y_train.mean()), "late_test": float(y_test.mean()),
        "metrics_full_test": metrics,
    }


def main():
    if "--retrain" in sys.argv or not MODEL_JSON.exists():
        model = train()
        MODEL_JSON.write_text(json.dumps(model, separators=(",", ":")), encoding="utf-8")
        print(f"Wrote {MODEL_JSON}")
    model = json.loads(MODEL_JSON.read_text(encoding="utf-8"))

    import csv
    with open(FIG_DIR / "model_comparison.csv", encoding="utf-8") as f:
        model["comparison"] = [{k: (v if k == "model" else float(v)) for k, v in row.items()}
                               for row in csv.DictReader(f)]

    figs = []
    for name, title in FIGURES:
        png = FIG_DIR / f"{name}.png"
        if png.exists():
            figs.append({"title": title,
                         "src": "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()})

    html = (APP / "template.html").read_text(encoding="utf-8")
    html = html.replace("/*__MODEL__*/null", json.dumps(model, separators=(",", ":")))
    html = html.replace("/*__FIGURES__*/[]", json.dumps(figs))
    (APP / "index.html").write_text(html, encoding="utf-8")
    print(f"Wrote {APP / 'index.html'} ({len(html) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
