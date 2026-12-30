"""FANSI - Female Artist Network Strength Index.

Persistence block (sections 3 of the source paper): f_i, Delta_k, retention.
Structural block (section 4): centrality ratios and tie-type composition per period.
Input: long participation table with columns exhibition_id, year, actor_id, gender (+ role).
"""
import itertools
import numpy as np
import pandas as pd
import networkx as nx


def _artists(df, role="artist"):
    d = df[df["role"] == role] if "role" in df.columns and role else df
    return d.dropna(subset=["gender"])


def frequency(df, T=None, role="artist"):
    """f_i = n_i / T, n_i = exhibitions of artist i in the corpus, T = years spanned by the corpus."""
    d = _artists(df, role)
    T = T or int(d["year"].max() - d["year"].min() + 1)
    g = d.groupby("actor_id").agg(n=("exhibition_id", "nunique"), n_years=("year", "nunique"),
                                  gender=("gender", "first"))
    g["f"] = g["n"] / T
    return g


def gaps(df, distinct_years=True, role="artist"):
    """Delta_k = year_(k+1) - year_k for each artist. With distinct_years=True gaps are
    computed between distinct years (Delta >= 1); otherwise between consecutive exhibitions (Delta >= 0)."""
    d = _artists(df, role)[["actor_id", "exhibition_id", "year", "gender"]].drop_duplicates()
    if distinct_years:
        d = d.drop_duplicates(["actor_id", "year"])
    d = d.sort_values(["actor_id", "year"])
    d["delta"] = d.groupby("actor_id")["year"].diff()
    return d.dropna(subset=["delta"])[["actor_id", "gender", "delta"]]


def retention(df, k=2, role="artist"):
    """R_k(g) = share of artists of gender g exhibiting in at least k distinct years."""
    fr = frequency(df, role=role)
    return (fr["n_years"] >= k).groupby(fr["gender"]).mean()


def persistence_summary(df, T=None, q=0.9, female="F", male="M", role="artist"):
    fr, gp = frequency(df, T, role), gaps(df, role=role)
    out = {}
    for g in (female, male):
        x = fr[fr["gender"] == g]
        out[g] = {"n_artists": len(x), "f_median": x["f"].median(), "f_mean": x["f"].mean(),
                  f"f_p{int(q*100)}": x["f"].quantile(q),
                  "R2": (x["n_years"] >= 2).mean(), "R3": (x["n_years"] >= 3).mean(),
                  "delta_mean": gp.loc[gp["gender"] == g, "delta"].mean(),
                  "delta_median": gp.loc[gp["gender"] == g, "delta"].median()}
    t = pd.DataFrame(out)
    t["ratio_F_M"] = t[female] / t[male]
    return t


def coexhibition_graph(df, role="artist", max_size=None):
    """Artist-artist projection: edge when two artists appear in the same exhibition (weight = n. of exhibitions)."""
    d = _artists(df, role)
    G = nx.Graph()
    G.add_nodes_from((a, {"gender": g}) for a, g in d.drop_duplicates("actor_id")[["actor_id", "gender"]].values)
    for _, grp in d.groupby("exhibition_id")["actor_id"]:
        a = sorted(set(grp))
        if max_size and len(a) > max_size:
            continue
        for u, v in itertools.combinations(a, 2):
            if G.has_edge(u, v):
                G[u][v]["weight"] += 1
            else:
                G.add_edge(u, v, weight=1)
    return G


def structural_profile(G, female="F", male="M", betweenness_k=None, seed=0):
    """Centrality ratios (F/M) and tie-type composition of one network."""
    gen = nx.get_node_attributes(G, "gender")
    F = [n for n in G if gen[n] == female]
    M = [n for n in G if gen[n] == male]
    deg = nx.degree_centrality(G)
    k = min(betweenness_k, len(G)) if betweenness_k else None
    btw = nx.betweenness_centrality(G, k=k, seed=seed)
    pr = nx.pagerank(G, weight="weight") if G.number_of_edges() else {n: 0 for n in G}
    ratio = lambda c: (np.mean([c[n] for n in F]) / np.mean([c[n] for n in M])
                       if F and M and np.mean([c[n] for n in M]) > 0 else np.nan)
    ff = sum(gen[u] == female and gen[v] == female for u, v in G.edges())
    mm = sum(gen[u] == male and gen[v] == male for u, v in G.edges())
    E = G.number_of_edges()
    pF = len(F) / max(len(F) + len(M), 1)
    out = {"n_F": len(F), "n_M": len(M), "share_F": pF,
           "degree_ratio": ratio(deg), "betweenness_ratio": ratio(btw), "pagerank_ratio": ratio(pr),
           "ties_FF": ff / E if E else np.nan, "ties_MM": mm / E if E else np.nan,
           "ties_FM": (E - ff - mm) / E if E else np.nan}
    out["homophily_FF"] = out["ties_FF"] / pF ** 2 if E and pF > 0 else np.nan
    return out


def structural_series(df, period_years=2, **kw):
    """structural_profile for consecutive periods (biennia by default)."""
    y0 = int(df["year"].min())
    per = y0 + ((df["year"] - y0) // period_years) * period_years
    rows = {}
    for p, d in df.groupby(per):
        rows[f"{int(p)}-{int(p) + period_years - 1}"] = structural_profile(coexhibition_graph(d), **kw)
    return pd.DataFrame(rows).T


def fansi_score(df, components=("R2", "f_p90", "degree_ratio", "betweenness_ratio"), **kw):
    """PROVISIONAL composite: geometric mean of F/M ratios (1 = parity, <1 = female disadvantage).
    Not defined in the source paper; to be validated by the authors before reporting."""
    ps = persistence_summary(df)["ratio_F_M"]
    sp = structural_profile(coexhibition_graph(df), **kw)
    vals = {c: (ps[c] if c in ps.index else sp[c]) for c in components}
    v = np.array([x for x in vals.values() if x and np.isfinite(x) and x > 0])
    return float(np.exp(np.log(v).mean())), vals
