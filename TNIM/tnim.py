"""TNIM - Transnationality Network Index Model.

Input: long participation table with columns exhibition_id, institution_id, actor_id, nationality (+ role).
"International" = nationality known and different from `home`.
"""
import itertools
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
import networkx as nx


def _prep(df, home="ES", role="artist"):
    d = df[df["role"] == role] if "role" in df.columns and role else df
    d = d.dropna(subset=["nationality"]).copy()
    d["intl"] = d["nationality"] != home
    return d


def _minmax(s):
    r = s.max() - s.min()
    return (s - s.min()) / r if r > 0 else s * 0.0


def beta_global(df, home="ES", universe="all"):
    """beta = |E| / (|I| * |A_int|): realised share of possible institution-international artist links.
    universe='all' counts every institution in the table; 'international' only those with >=1 international artist."""
    d = _prep(df, home)
    di = d[d["intl"]]
    E = di.drop_duplicates(["institution_id", "actor_id"]).shape[0]
    nI = d["institution_id"].nunique() if universe == "all" else di["institution_id"].nunique()
    return E / (nI * di["actor_id"].nunique())


def coverage(df, home="ES"):
    """beta_i = distinct international artists of institution i / international artists in the system;
    n_nat = distinct international nationalities; COV = 100 * mean(minmax(beta_i), minmax(n_nat))."""
    di = _prep(df, home).query("intl")
    g = di.groupby("institution_id").agg(n_intl=("actor_id", "nunique"), n_nat=("nationality", "nunique"))
    g["beta_i"] = g["n_intl"] / di["actor_id"].nunique()
    g["COV"] = 100 * (_minmax(g["beta_i"]) + _minmax(g["n_nat"])) / 2
    return g.sort_values("COV", ascending=False)


def exhibition_diversity(df, home="ES"):
    """Per exhibition, over its international artists: K, Shannon H, evenness J = H / ln K (0 if K = 1),
    Simpson 1 - sum p^2, max share, concentration = (1 - J) * max_share."""
    di = _prep(df, home).query("intl").drop_duplicates(["exhibition_id", "actor_id"])
    rows = []
    for (e, i), s in di.groupby(["exhibition_id", "institution_id"])["nationality"]:
        p = s.value_counts(normalize=True).values
        K = len(p)
        H = float(-(p * np.log(p)).sum())
        J = H / np.log(K) if K > 1 else 0.0
        rows.append((e, i, K, H, J, 1 - float((p ** 2).sum()), p.max(), (1 - J) * p.max()))
    return pd.DataFrame(rows, columns=["exhibition_id", "institution_id", "K", "shannon", "evenness",
                                       "simpson", "max_share", "concentration"])


def diversification(df, home="ES", min_exhibitions=1):
    """Institution level: mean evenness, share of mixed exhibitions (K >= 2), mean concentration index."""
    ex = exhibition_diversity(df, home)
    g = ex.groupby("institution_id").agg(n_exh=("exhibition_id", "nunique"), evenness=("evenness", "mean"),
                                         pct_mixed=("K", lambda k: (k >= 2).mean()),
                                         concentration=("concentration", "mean"))
    return g[g["n_exh"] >= min_exhibitions].sort_values("concentration")


def ei_index(df, home="ES", mode="pairs"):
    """E-I = (E - I) / (E + I) per institution.
    mode='pairs': E/I = hetero-/homo-national pairs of artists co-appearing in an exhibition.
    mode='composition': E/I = international / home artists of the institution."""
    d = _prep(df, home).drop_duplicates(["exhibition_id", "actor_id"])
    if mode == "composition":
        a = d.drop_duplicates(["institution_id", "actor_id"]).groupby("institution_id")["intl"].agg(["sum", "count"])
        E, I = a["sum"], a["count"] - a["sum"]
        return pd.DataFrame({"E": E, "I": I, "EI": (E - I) / (E + I), "n_artists": a["count"]})
    acc = defaultdict(lambda: [0, 0])
    for (e, i), s in d.groupby(["exhibition_id", "institution_id"])["nationality"]:
        c = s.value_counts().values
        n = c.sum()
        homo = int((c * (c - 1) // 2).sum())
        acc[i][0] += n * (n - 1) // 2 - homo
        acc[i][1] += homo
    t = pd.DataFrame(acc, index=["E", "I"]).T
    t["EI"] = (t["E"] - t["I"]) / (t["E"] + t["I"]).replace(0, np.nan)
    t["n_artists"] = d.groupby("institution_id")["actor_id"].nunique()
    return t


def bridge_role(df, home="ES", min_shared=1, weight="count"):
    """BR = betweenness centrality in the institution-institution projection, where two institutions are
    linked when they share >= min_shared international nationalities. Returns (table, graph)."""
    di = _prep(df, home).query("intl")
    sets = di.groupby("institution_id")["nationality"].agg(set)
    G = nx.Graph()
    G.add_nodes_from(sets.index)
    for u, v in itertools.combinations(sets.index, 2):
        s = len(sets[u] & sets[v])
        if s >= min_shared:
            G.add_edge(u, v, shared=s, jaccard=s / len(sets[u] | sets[v]))
    br = nx.betweenness_centrality(G, normalized=True)
    t = pd.DataFrame({"BR": br, "degree": dict(G.degree()), "n_nat": sets.map(len)})
    return t.sort_values("BR", ascending=False), G


def artist_integration(df, home="ES", min_artists=30):
    """INT_i = mean number of institutions in which the international artists of institution i exhibit."""
    di = _prep(df, home).query("intl").drop_duplicates(["institution_id", "actor_id"])
    n_inst = di.groupby("actor_id")["institution_id"].nunique().rename("n_inst")
    di = di.join(n_inst, on="actor_id")
    g = di.groupby("institution_id").agg(n_intl=("actor_id", "nunique"), INT=("n_inst", "mean"))
    return g[g["n_intl"] >= min_artists].sort_values("INT", ascending=False)


def nationality_coverage(df, home="ES"):
    """beta_nat = institutions showing the nationality / all institutions; COV_nat = 100 * mean of
    min-max normalised n_inst and n_exh."""
    d = _prep(df, home)
    g = d[d["intl"]].groupby("nationality").agg(n_inst=("institution_id", "nunique"),
                                                n_exh=("exhibition_id", "nunique"), n_artists=("actor_id", "nunique"))
    g["beta_nat"] = g["n_inst"] / d["institution_id"].nunique()
    g["COV_nat"] = 100 * (_minmax(g["n_inst"]) + _minmax(g["n_exh"])) / 2
    return g.sort_values("COV_nat", ascending=False)


def partner_diversity(df, home="ES", include_home=True):
    """For each nationality, distribution of the nationalities it co-appears with in exhibitions:
    evenness J, max share, DIV = 100 * mean(J, 1 - max_share)."""
    d = _prep(df, home).drop_duplicates(["exhibition_id", "actor_id"])
    if not include_home:
        d = d[d["intl"]]
    pairs = defaultdict(Counter)
    for _, s in d.groupby("exhibition_id")["nationality"]:
        c = s.value_counts()
        for a, b in itertools.combinations(c.index, 2):
            pairs[a][b] += c[a] * c[b]
            pairs[b][a] += c[a] * c[b]
    rows = {}
    for n, cnt in pairs.items():
        p = np.array(list(cnt.values()), float)
        p /= p.sum()
        J = float(-(p * np.log(p)).sum() / np.log(len(p))) if len(p) > 1 else 0.0
        rows[n] = {"n_partners": len(p), "evenness": J, "max_share": p.max(), "DIV": 100 * (J + 1 - p.max()) / 2}
    return pd.DataFrame(rows).T.drop(index=home, errors="ignore").sort_values("DIV", ascending=False)


def bipartite_graph(df, min_weight=2, roles=("artist", "curator")):
    """Actor-institution graph; edges with fewer than `min_weight` collaborations are dropped."""
    d = df[df["role"].isin(roles)] if "role" in df.columns else df
    wgt = d.groupby(["institution_id", "actor_id"])["exhibition_id"].nunique()
    wgt = wgt[wgt >= min_weight]
    nat = d.drop_duplicates("actor_id").set_index("actor_id")["nationality"]
    G = nx.Graph()
    for (i, a), x in wgt.items():
        G.add_node(i, kind="institution")
        G.add_node(a, kind="actor", nationality=nat.get(a))
        G.add_edge(i, a, weight=int(x))
    return G


def network_metrics(G, home="ES", betweenness_k=None, seed=0):
    """Degree, betweenness, Louvain communities (resolution 1) and betweenness summed by nationality."""
    deg = nx.degree_centrality(G)
    k = min(betweenness_k, len(G)) if betweenness_k else None
    btw = nx.betweenness_centrality(G, k=k, seed=seed)
    comms = nx.community.louvain_communities(G, weight="weight", resolution=1, seed=seed)
    cid = {n: c for c, s in enumerate(comms) for n in s}
    nodes = pd.DataFrame({"kind": nx.get_node_attributes(G, "kind"), "nationality": nx.get_node_attributes(G, "nationality"),
                          "degree": deg, "betweenness": btw, "community": cid})
    act = nodes[nodes["kind"] == "actor"]
    by_nat = act.groupby("nationality")["betweenness"].agg(["sum", "mean", "count"]).sort_values("sum", ascending=False)
    mix = act.groupby("community")["nationality"].agg(n_actors="count", n_nat="nunique",
                                                      share_home=lambda s: (s == home).mean())
    return {"nodes": nodes, "betweenness_by_nationality": by_nat, "community_mix": mix,
            "modularity": nx.community.modularity(G, comms, weight="weight")}
