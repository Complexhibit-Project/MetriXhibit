"""ENPTM - Exhibition Network Phase Transition Model.

Pipeline: time windows -> size-controlled (rarefied) bipartite snapshots -> structural state vector
-> change score + change-point segmentation with permutation test -> alignment with external factors.
Input: long participation table with columns exhibition_id, institution_id, actor_id and a time column.
"""
import numpy as np
import pandas as pd
import networkx as nx

SIZE_COLS = ("n_exhibitions", "n_inst", "n_actors", "n_edges")


def _gini(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum())) if n and x.sum() > 0 else np.nan


def snapshot_metrics(d, seed=0):
    """Structural state vector of one window (actor-institution bipartite graph)."""
    e = d.drop_duplicates(["institution_id", "actor_id"])
    B = nx.Graph()
    inst = ["i::" + str(x) for x in e["institution_id"]]
    act = ["a::" + str(x) for x in e["actor_id"]]
    B.add_edges_from(zip(inst, act))
    I, A = set(inst), set(act)
    k = np.array([v for _, v in B.degree()], float)
    ka = np.array([B.degree(a) for a in A], float)
    ki = np.array([B.degree(i) for i in I], float)
    comms = nx.community.louvain_communities(B, seed=seed)
    P = nx.bipartite.projected_graph(B, I)
    return {"n_exhibitions": d["exhibition_id"].nunique(), "n_inst": len(I), "n_actors": len(A),
            "n_edges": B.number_of_edges(),
            "density": B.number_of_edges() / (len(I) * len(A)),
            "mean_degree_actor": ka.mean(),
            "kappa": (k ** 2).mean() / k.mean(),
            "gcc": len(max(nx.connected_components(B), key=len)) / len(B),
            "modularity": nx.community.modularity(B, comms),
            "gini_inst_degree": _gini(ki),
            "inst_clustering": nx.average_clustering(P),
            "actor_reuse": float((ka >= 2).mean())}


def make_windows(df, time_col="year", width=1, step=1):
    t0, t1 = df[time_col].min(), df[time_col].max()
    out, s = [], t0
    while s + width - 1 <= t1:
        out.append((s, s + width - 1))
        s += step
    return out


def metric_series(df, time_col="year", width=1, step=1, rarefy=True, n_exhibitions=None, n_rep=20, seed=0):
    """State vector per window. With rarefy=True every window is subsampled to the same number of
    exhibitions (default: the minimum across windows) and metrics are averaged over n_rep draws, so that
    changes in data volume or coverage are not read as structural change."""
    rng = np.random.default_rng(seed)
    wins = make_windows(df, time_col, width, step)
    parts = [df[(df[time_col] >= a) & (df[time_col] <= b)] for a, b in wins]
    ids = [p["exhibition_id"].unique() for p in parts]
    n = n_exhibitions or min(len(x) for x in ids)
    reps = n_rep if rarefy else 1
    acc = []
    for r in range(reps):
        prev, rows = None, []
        for p, x in zip(parts, ids):
            s = p[p["exhibition_id"].isin(rng.choice(x, size=min(n, len(x)), replace=False))] if rarefy else p
            m = snapshot_metrics(s, seed=seed + r)
            actors = set(s["actor_id"])
            m["actor_turnover"] = 1 - len(actors & prev) / len(actors | prev) if prev is not None else np.nan
            prev = actors
            rows.append(m)
        acc.append(pd.DataFrame(rows))
    M = sum(acc) / reps
    M.index = [a if width == 1 else f"{a}-{b}" for a, b in wins]
    M["n_exhibitions_full"] = [len(x) for x in ids]
    return M


def _state(M, exclude=()):
    cols = [c for c in M.columns if c not in SIZE_COLS + ("n_exhibitions_full",) + tuple(exclude)]
    return M[cols].bfill()


def change_score(M, exclude=()):
    """C_t = root mean square, over metrics, of the robust z-score of the first difference
    (median / MAD scaling, with the scale floored at half the standard deviation so that
    near-constant metrics do not produce spurious peaks). Returns (C, z)."""
    D = _state(M, exclude).diff().iloc[1:]
    med = D.median()
    mad = 1.4826 * (D - med).abs().median()
    mad = np.maximum(mad, 0.5 * D.std(ddof=0)).replace(0, np.nan)
    z = (D - med) / mad
    return np.sqrt((z ** 2).mean(axis=1)).rename("change_score"), z


def _best_split(X, min_size):
    n = len(X)
    tot = ((X - X.mean(0)) ** 2).sum()
    best, tau = 0.0, None
    for t in range(min_size, n - min_size + 1):
        g = tot - ((X[:t] - X[:t].mean(0)) ** 2).sum() - ((X[t:] - X[t:].mean(0)) ** 2).sum()
        if g > best:
            best, tau = g, t
    return best / tot if tot > 0 else 0.0, tau


def segment(M, exclude=(), min_size=2, n_perm=999, alpha=0.05, seed=0):
    """Binary segmentation of the standardised state vector (least-squares cost). Each split is kept
    only if its explained-variance gain exceeds the permutation null (row order shuffled)."""
    S = _state(M, exclude)
    X = ((S - S.mean()) / S.std(ddof=0).replace(0, 1)).values
    rng = np.random.default_rng(seed)
    found = []

    def rec(lo, hi):
        if hi - lo < 2 * min_size:
            return
        g, t = _best_split(X[lo:hi], min_size)
        if t is None:
            return
        null = [_best_split(X[lo:hi][rng.permutation(hi - lo)], min_size)[0] for _ in range(n_perm)]
        p = (1 + sum(v >= g for v in null)) / (n_perm + 1)
        if p <= alpha:
            found.append({"first_window_of_new_regime": S.index[lo + t], "gain": g, "p_value": p})
            rec(lo, lo + t)
            rec(lo + t, hi)

    rec(0, len(X))
    cols = ["first_window_of_new_regime", "gain", "p_value"]
    return pd.DataFrame(found, columns=cols).sort_values("first_window_of_new_regime").reset_index(drop=True)


def detect_transitions(M, threshold=3.0, **kw):
    """Combines the two detectors: abrupt jumps (change score above threshold) and regime shifts (segmentation)."""
    C, z = change_score(M, kw.get("exclude", ()))
    jumps = pd.DataFrame({"change_score": C, "n_metrics_abs_z_gt_3": (z.abs() > 3).sum(axis=1),
                          "leading_metric": z.abs().idxmax(axis=1)})
    jumps["flag"] = jumps["change_score"] > threshold
    return {"jumps": jumps, "regimes": segment(M, **kw), "z": z}


def early_warning(M, metric, window=5):
    """Rolling variance and lag-1 autocorrelation of one metric (critical-slowing-down indicators)."""
    s = M[metric]
    return pd.DataFrame({"variance": s.rolling(window).var(),
                         "lag1_autocorr": s.rolling(window).apply(lambda x: pd.Series(x).autocorr(1), raw=False)})


def align_events(transitions, events, tolerance=1):
    """Match detected transition dates with a user-supplied table of external events
    (columns: date, label, type). Numeric time index required."""
    rows = []
    for t in transitions:
        near = events[(events["date"] - t).abs() <= tolerance]
        if near.empty:
            rows.append({"transition": t, "event": None, "type": None, "lag": np.nan})
        for _, e in near.iterrows():
            rows.append({"transition": t, "event": e["label"], "type": e["type"], "lag": t - e["date"]})
    return pd.DataFrame(rows)


def covariate_association(M, covariates, max_lag=2, exclude=()):
    """Spearman correlation between first differences of each metric and of each external covariate,
    with the covariate leading by 0..max_lag steps. Exploratory only (short series, no causal claim)."""
    D = _state(M, exclude).diff()
    C = covariates.reindex(M.index).diff()
    rows = []
    for c in C.columns:
        for lag in range(max_lag + 1):
            for m in D.columns:
                x = pd.concat([D[m], C[c].shift(lag)], axis=1).dropna()
                rows.append({"covariate": c, "lag": lag, "metric": m, "n": len(x),
                             "spearman": x.iloc[:, 0].corr(x.iloc[:, 1], method="spearman") if len(x) > 3 else np.nan})
    return pd.DataFrame(rows)
