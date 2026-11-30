"""Logic for the allocation app. There is no web code in this file, so it can be tested on its own."""
import json
import os
import tempfile

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

import datagen as D
import matching as M
import stress as S

MAX_STUDENTS = 300
MAX_RANK = max(D.RANK_POINTS)                     # students may rank up to 5 projects
CHOSEN = "Linear (p=1)"
if os.path.exists("chosen_method.json"):
    with open("chosen_method.json") as f:
        CHOSEN = json.load(f)["chosen_method"]
METHODS = ["Greedy (first come, first served)"] + M.METHOD_NAMES
METHOD_CHOICES = [f"Recommended: {CHOSEN}"] + METHODS
RANK_LABELS = ["1st", "2nd", "3rd", "4th", "5th", "not listed"]


# ---------- building a problem ----------
def make_synthetic(seed, n_students, places_ratio, pop_weight):
    inst = S.build(int(seed), n_students=int(n_students), places_ratio=float(places_ratio),
                   pop_weight=float(pop_weight))
    inst["titles"] = D.PROJECTS["title"]
    inst["source"] = "synthetic"
    return inst


def _clean(df):
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].astype(str).str.strip()
    return df


def from_csv(prefs, caps):
    """prefs: student_id, project_id, rank (1 = favourite).  caps: project_id, capacity, and optionally title."""
    prefs, caps = _clean(prefs), _clean(caps)
    for label, df, need in [("preferences file", prefs, {"student_id", "project_id", "rank"}),
                            ("places file", caps, {"project_id", "capacity"})]:
        missing = need - set(df.columns)
        if missing:
            raise ValueError(f"The {label} is missing the column(s): {', '.join(sorted(missing))}. "
                             f"Columns found: {', '.join(df.columns)}")
    rank = pd.to_numeric(prefs["rank"], errors="coerce")
    if rank.isna().any() or ((rank % 1) != 0).any() or not rank.between(1, MAX_RANK).all():
        raise ValueError(f"Every rank must be a whole number from 1 to {MAX_RANK}.")
    prefs["rank"] = rank.astype(int)
    cap = pd.to_numeric(caps["capacity"], errors="coerce")
    if cap.isna().any() or ((cap % 1) != 0).any() or (cap < 1).any():
        raise ValueError("Every capacity must be a whole number of at least 1.")
    caps["capacity"] = cap.astype(int)
    if caps["project_id"].duplicated().any():
        raise ValueError("The places file lists the same project more than once.")
    unknown = sorted(set(prefs["project_id"].astype(str)) - set(caps["project_id"].astype(str)))
    if unknown:
        raise ValueError("The preferences name projects that are not in the places file: " + ", ".join(unknown[:5]))
    if prefs.duplicated(["student_id", "project_id"]).any():
        raise ValueError("A student lists the same project more than once.")
    if prefs.duplicated(["student_id", "rank"]).any():
        raise ValueError("A student gives two projects the same rank.")
    students = prefs["student_id"].drop_duplicates().tolist()          # keeps the order of the file
    if len(students) > MAX_STUDENTS:
        raise ValueError(f"This app handles up to {MAX_STUDENTS} students (the file has {len(students)}).")
    if caps["capacity"].sum() < len(students):
        raise ValueError(f"There are {len(students)} students but only {int(caps['capacity'].sum())} places in total.")
    projects = caps["project_id"].tolist()
    rank_table = pd.DataFrame(M.UNLISTED_RANK, index=students, columns=projects, dtype=int)
    for r in prefs.itertuples(index=False):
        rank_table.loc[r.student_id, r.project_id] = r.rank
    score = rank_table.apply(lambda col: col.map(lambda r: float(D.RANK_POINTS.get(r, 0))))
    titles = caps.set_index("project_id")["title"] if "title" in caps.columns else pd.Series(projects, index=projects)
    return {"students": None, "score": score, "rank_table": rank_table,
            "capacity": caps.set_index("project_id")["capacity"].copy(), "titles": titles, "source": "uploaded"}


# ---------- running a method ----------
def run_method(inst, label):
    name = CHOSEN if label.startswith("Recommended") else label
    score, rt, cap = inst["score"], inst["rank_table"], inst["capacity"]
    if name.startswith("Greedy"):
        assign = M.match_greedy(score, rt, cap, list(score.index))
    else:
        assign = M.solve(name, score, rt, cap)
    problems = M.validate(assign, score, cap)
    if problems != ["valid"]:
        raise ValueError("Internal check failed: " + "; ".join(problems))
    return name, assign.reindex(score.index)


def outcome_table(inst, assign):
    out = M.outcomes(assign, inst["score"], inst["rank_table"])
    return pd.DataFrame({
        "student": [str(s) for s in out.index],
        "project": out["project"].values,
        "title": inst["titles"].reindex(out["project"]).values,
        "rank they gave it": out["rank"].map(lambda r: "not listed" if r == M.UNLISTED_RANK else int(r)).values,
        "happiness (0-10)": out["score"].round(1).values})


def summary_numbers(inst, assign):
    out = M.outcomes(assign, inst["score"], inst["rank_table"])
    f = M.fairness(out)
    f["not on list %"] = 100 * (out["rank"] == M.UNLISTED_RANK).mean()
    f["top-3 %"] = 100 * (out["rank"] <= 3).mean()
    return f


def summary_markdown(name, inst, f):
    n, places = len(inst["score"]), int(inst["capacity"].sum())
    worst = "not on their list" if f["worst rank"] == M.UNLISTED_RANK else f"choice number {int(f['worst rank'])}"
    note = ("Happiness uses preference points only (1st = 10, 2nd = 8, 3rd = 6, 4th = 4, 5th = 2, not listed = 0)."
            if inst["source"] == "uploaded" else
            "Happiness = 70% preference points + 30% how well the student's skills fit (made-up data).")
    return (f"### Result: {name}\n{n} students, {places} places.\n\n{note}\n\n"
            "| Measure | Value |\n|---|---|\n"
            f"| Average happiness (0-10) | {f['average happiness']:.2f} |\n"
            f"| Average of the unhappiest 10% | {f['bottom 10% average']:.2f} |\n"
            f"| Lowest happiness | {f['lowest happiness']:.1f} |\n"
            f"| Students who got a top-3 choice | {f['top-3 %']:.0f}% |\n"
            f"| Students with their 4th or 5th choice, or worse | {f['unhappy % (rank 4 or worse)']:.0f}% |\n"
            f"| Students placed on a project they did not list | {f['not on list %']:.0f}% |\n"
            f"| Worst outcome for any student | {worst} |\n")


def rank_plot(inst, assign, name):
    out = M.outcomes(assign, inst["score"], inst["rank_table"])
    counts = np.bincount(out["rank"], minlength=7)[1:]
    fig = Figure(figsize=(6, 3.2))
    ax = fig.subplots()
    ax.bar(RANK_LABELS, counts, color=["#2a9d8f"] * 3 + ["#e9c46a", "#e9c46a", "#e76f51"])
    ax.set_ylabel("Number of students")
    ax.set_title(f"What each student got ({name.split(' (')[0]})", fontsize=10)
    fig.tight_layout()
    return fig


def save_csv(table):
    path = os.path.join(tempfile.mkdtemp(), "assignments.csv")
    table.to_csv(path, index=False)
    return path


# ---------- comparing all methods ----------
def compare_all(inst):
    rows = []
    for name in METHODS:
        _, a = run_method(inst, name)
        f = summary_numbers(inst, a)
        rows.append({"method": name, "average happiness": round(f["average happiness"], 2),
                     "unhappiest 10% average": round(f["bottom 10% average"], 2),
                     "lowest happiness": round(f["lowest happiness"], 1), "top-3 %": round(f["top-3 %"], 0),
                     "rank 4 or worse %": round(f["unhappy % (rank 4 or worse)"], 0),
                     "not listed %": round(f["not on list %"], 0), "worst rank": int(f["worst rank"])})
    df = pd.DataFrame(rows)
    fig = Figure(figsize=(7, 3.4))
    ax = fig.subplots()
    x = np.arange(len(df))
    ax.bar(x - 0.2, df["average happiness"], 0.4, label="average")
    ax.bar(x + 0.2, df["unhappiest 10% average"], 0.4, label="unhappiest 10%")
    ax.set_xticks(x)
    ax.set_xticklabels([m.split(" (")[0] for m in df["method"]], rotation=20, fontsize=8)
    ax.set_ylabel("Happiness (0-10)")
    ax.set_title("All methods on this data", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    return df, fig


# ---------- explaining one student ----------
def _find(index, sid):
    for s in index:
        if str(s) == str(sid):
            return s
    raise ValueError(f"Unknown student: {sid}")


def explain(inst, assign, name, sid):
    score, rt, cap, titles = inst["score"], inst["rank_table"], inst["capacity"], inst["titles"]
    order = list(score.index)
    sid = _find(order, sid)
    got = assign[sid]
    got_rank = int(rt.loc[sid, got])
    lines = [f"### {sid} was placed on {got} ({titles[got]})"]
    if got_rank == M.UNLISTED_RANK:
        lines.append("This project is **not on their list**. The method only does this when none of the student's "
                     "listed projects can take them.")
    else:
        lines.append(f"It is their **choice number {got_rank}**, with a happiness score of {score.loc[sid, got]:.1f}.")
    listed = rt.loc[sid][rt.loc[sid] < M.UNLISTED_RANK].sort_values()
    lines.append("Their list: " + ", ".join(f"{int(r)}. {p}" for p, r in listed.items()))
    better = [p for p, r in listed.items() if r < got_rank]
    if not better:
        lines.append("Nothing they ranked higher was passed over.")
        return "\n\n".join(lines)

    lines.append("**Projects they ranked higher, and what happened to them:**")
    pos = order.index(sid)
    for p in better:
        recips = assign[assign == p].index
        ranks_given = rt.loc[recips, p].astype(int).sort_values()
        txt = f"- **{p} ({titles[p]})**, their choice {int(listed[p])}: "
        if name.startswith("Greedy"):
            taken_before = int(sum(assign[s] == p for s in order[:pos]))
            if taken_before >= cap[p]:
                txt += (f"all {int(cap[p])} places were already taken by the students ahead in the list "
                        f"(this student is number {pos + 1} of {len(order)}).")
            else:
                txt += (f"it still had a place at their turn, but Greedy picks the free project with the highest "
                        f"happiness score, and that was {got} ({score.loc[sid, got]:.1f} vs {score.loc[sid, p]:.1f}).")
        elif len(recips) >= cap[p]:
            lower = int((ranks_given > listed[p]).sum())
            txt += (f"all {int(cap[p])} places were filled, by students who ranked it: "
                    + ", ".join(str(int(r)) for r in ranks_given) + ". ")
            if lower:
                txt += f"{lower} of them ranked it lower than this student did. "
            txt += ("The method judged that swapping this student in would not improve the overall result "
                    "under its rule (ties are possible).")
        else:
            txt += (f"it still had {int(cap[p] - len(recips))} free place(s) at the end. This is a trade-off in the "
                    f"overall result: the method judged the current placements to be worth more under its rule "
                    f"(this student's happiness: {score.loc[sid, p]:.1f} there vs {score.loc[sid, got]:.1f} here).")
        lines.append(txt)
    lines.append("*This explains what the method did. It does not say the result is fair or the best possible "
                 "under any other rule.*")
    return "\n\n".join(lines)
