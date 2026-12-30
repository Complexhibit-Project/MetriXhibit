"""Synthetic participation table for testing. It contains NO real data and must never be reported as a result."""
import numpy as np
import pandas as pd


def make_corpus(seed=0, n_inst=40, n_artists=1500, years=range(2007, 2021), exh_per_year=250,
                break_year=2013, n_comm=4, p_female=0.35, p_home=0.5, strength=0.03):
    """Corpus with a planted structural change: from `break_year` on, institutions draw
    artists mostly from their own community (the network becomes more modular).
    `strength` is the weight multiplier applied to out-of-community artists (1 = no change)."""
    rng = np.random.default_rng(seed)
    inst_comm = rng.integers(0, n_comm, n_inst)
    art_comm = rng.integers(0, n_comm, n_artists)
    weight = rng.pareto(1.5, n_artists) + 1
    gender = np.where(rng.random(n_artists) < p_female, "F", "M")
    foreign = ["US", "FR", "DE", "IT", "GB", "PT", "AR", "MX", "BR", "JP"]
    nat = np.where(rng.random(n_artists) < p_home, "ES", rng.choice(foreign, n_artists))
    rows, eid = [], 0
    for y in years:
        for _ in range(exh_per_year):
            eid += 1
            i = rng.integers(0, n_inst)
            k = int(min(8, rng.geometric(0.45)))
            p = weight.copy()
            if y >= break_year:
                p = np.where(art_comm == inst_comm[i], p, p * strength)
            arts = rng.choice(n_artists, size=k, replace=False, p=p / p.sum())
            for a in arts:
                rows.append((f"E{eid}", y, f"I{i}", f"A{a}", "artist", gender[a], nat[a]))
    return pd.DataFrame(rows, columns=["exhibition_id", "year", "institution_id", "actor_id",
                                       "role", "gender", "nationality"])
