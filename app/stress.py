"""Builds synthetic datasets with adjustable difficulty, for stress tests."""
import math
import numpy as np
import pandas as pd
import datagen as D


def scaled_capacity(n_students, places_ratio):
    """Spread (places_ratio * n_students) places over the 10 projects, in proportion to their usual sizes."""
    base = D.PROJECTS["capacity"].astype(float)
    total = max(n_students, math.ceil(places_ratio * n_students))
    raw = base / base.sum() * total
    cap = np.floor(raw).astype(int).clip(lower=1)
    remainder = (raw - np.floor(raw)).sort_values(ascending=False)
    i = 0
    while cap.sum() < total:                      # hand the leftover places to the biggest remainders
        cap.loc[remainder.index[i % len(remainder)]] += 1
        i += 1
    return cap


def make_preferences_custom(fit, projects, rng, pop_weight, top_k=5):
    noise = rng.random(fit.shape)
    utility = pop_weight * projects["appeal"].values + 0.3 * fit.values + 0.2 * noise
    utility = pd.DataFrame(utility, index=fit.index, columns=fit.columns)
    rows = []
    for sid, u in utility.iterrows():
        best = u.sort_values(ascending=False).index[:top_k]
        for rank, pid in enumerate(best, start=1):
            rows.append((sid, pid, rank))
    return pd.DataFrame(rows, columns=["student_id", "project_id", "rank"])


def build(seed, n_students=40, places_ratio=1.1, pop_weight=0.5, w_pref=0.7, top_k=5):
    """pop_weight: how strongly students share the same favourites. w_pref: weight on preference in the score."""
    n_students, top_k = int(n_students), int(top_k)
    rng = np.random.default_rng(seed)
    projects = D.PROJECTS.copy()
    projects["capacity"] = scaled_capacity(n_students, places_ratio)
    students = D.make_students(n_students, rng)
    fit = D.fit_matrix(students, projects)
    prefs = make_preferences_custom(fit, projects, rng, pop_weight, top_k)
    rank_table = (prefs.pivot(index="student_id", columns="project_id", values="rank")
                  .reindex(index=students.index, columns=projects.index).fillna(D.UNLISTED_RANK).astype(int))
    pref_points = rank_table.apply(lambda col: col.map(lambda r: D.RANK_POINTS.get(r, 0)))
    score = (w_pref * pref_points + (1 - w_pref) * 10 * fit).round(2)
    return {"students": students, "score": score, "rank_table": rank_table,
            "capacity": projects["capacity"].copy()}
