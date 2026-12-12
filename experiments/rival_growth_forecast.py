"""Experiment (tick ~4250): can visible holdings forecast a rival's NEV growth over the next 300 ticks?

Data comes from Banjoberg (public leaderboard and macro_sectors, 50-tick buckets). The model is trained walk-forward
and compared with persistence (last 300 ticks' growth) and zero. Result at tick 4250: **no**. Gradient boosting scored
-3% against persistence and ridge -47%; persistence gets the direction right 68% of the time. The game hides fleets,
cash and revenue lines, so the visible features (NEV, off-Earth assets, contracts) can't anticipate step changes like
Starbound's (+$20M in 300 ticks on flat assets). Use it as a screen for momentum and asset build-ups, not a forecast.

    # pull (needs LAKE_PUBLIC_URL, LAKE_INTERNAL_KEY), see the two queries in the docstring of pull() below
    uv run --with scikit-learn --with pandas python experiments/rival_growth_forecast.py <dir with lb.json, macro.json>
"""
import json, sys, numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
S = sys.argv[1]
lb = json.load(open(f"{S}/lb.json")); mc = json.load(open(f"{S}/macro.json"))
d = pd.DataFrame(lb["rows"], columns=lb["columns"]).sort_values(["company_id", "t"])
m = pd.DataFrame(mc["rows"], columns=mc["columns"]).pivot(index="t", columns="sector_id", values=["px", "sup"])
m.columns = [f"{a}_{b}" for a, b in m.columns]
d = d.join(m, on="t")
d["assets"] = d["assets"].fillna(0); d["orbit"] = d["orbit"].astype(float)
H = 300; STEP = 50; k = H // STEP
g = d.groupby("company_id")
for w in (2, 6):                                          # 100 and 300 ticks back
    d[f"g{w*STEP}"] = (d["nev"] - g["nev"].shift(w)) / (w * STEP)
    d[f"da{w*STEP}"] = (d["assets"] - g["assets"].shift(w)) / (w * STEP)
d["accel"] = d["g100"] - d["g300"]
d["asset_share"] = d["assets"] / d["nev"].clip(lower=1)
d["lognev"] = np.log(d["nev"].clip(lower=1))
d["cash_like"] = d["nev"] - d["assets"]                    # NEV not in off-Earth assets
d["dcomp_sup"] = d["sup_orbital_compute"] - d.groupby("company_id")["sup_orbital_compute"].shift(6)
d["y"] = (g["nev"].shift(-k) - d["nev"]) / H                # target: NEV growth per tick over the next 300 ticks
F = ["lognev", "g100", "g300", "accel", "da100", "da300", "asset_share", "cash_like", "cc", "rud", "rfp", "util", "orbit",
     "rel", "px_orbital_compute", "sup_orbital_compute", "dcomp_sup", "px_beamed_energy", "sup_beamed_energy"]
d = d[d["company_id"] != "co-36927"]                       # rivals only
active = d.groupby("company_id")["nev"].transform(lambda s: s.max() - s.min()) > 50_000   # drop idle shells
d = d[active]
data = d.dropna(subset=F + ["y"])
print(f"{data.company_id.nunique()} active rivals, {len(data)} labelled rows, ticks {data.t.min()}..{data.t.max()}")
res = {"persistence(g300)": [], "zero": [], "ridge": [], "gbm": []}; dirhit = {"persistence(g300)": [], "gbm": []}
imp = np.zeros(len(F))
for T in range(2000, int(data.t.max()) + 1, 200):           # walk-forward: train on labels known before T
    tr = data[data.t + H <= T]; te = data[data.t == T]
    if len(tr) < 200 or te.empty: continue
    y = te["y"].values
    preds = {"persistence(g300)": te["g300"].values, "zero": np.zeros(len(te))}
    preds["ridge"] = Ridge(alpha=10).fit((tr[F] - tr[F].mean()) / (tr[F].std() + 1e-9), tr["y"]).predict((te[F] - tr[F].mean()) / (tr[F].std() + 1e-9))
    gb = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0, loss="huber").fit(tr[F], tr["y"])
    preds["gbm"] = gb.predict(te[F]); imp += gb.feature_importances_
    for n, p in preds.items():
        res[n].append(np.mean(np.abs(p - y)))
    for n in dirhit:
        mask = np.abs(y) > 500
        if mask.any(): dirhit[n].append(np.mean(np.sign(preds[n][mask]) == np.sign(y[mask])))
print(f"walk-forward folds: {len(res['gbm'])}")
base = np.mean(res["persistence(g300)"])
for n, v in res.items():
    print(f"  {n:<18} MAE ${np.mean(v):>7,.0f}/tick   skill vs persistence {1 - np.mean(v)/base:+.0%}")
for n, v in dirhit.items():
    print(f"  {n:<18} gets up/down right {np.mean(v):.0%} of the time (|growth|>$500/tick)")
print("what drives the forecast (gbm importance):")
for f, v in sorted(zip(F, imp / imp.sum()), key=lambda x: -x[1])[:8]:
    print(f"  {f:<20} {v:.2f}")
# forecast now
gb = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0, loss="huber").fit(data[F], data["y"])
now = d[d.t == d.t.max()].dropna(subset=F).copy()
now["forecast"] = gb.predict(now[F])
now = now.sort_values("forecast", ascending=False)
print(f"\nforecast NEV growth per tick, next {H} ticks, from tick {now.t.max()}:")
print(now[["name", "company_id", "nev", "assets", "g100", "g300", "forecast"]].head(10).round(0).to_string(index=False))
print("\nmost likely to lose:")
print(now[["name", "company_id", "nev", "g300", "forecast"]].tail(5).round(0).to_string(index=False))
