import numpy as np
import tnim
from synthetic_data import make_corpus

df = make_corpus(seed=1)


def test_tnim():
    b = tnim.beta_global(df)
    assert 0 < b <= 1
    cov = tnim.coverage(df)
    assert np.isclose(cov["beta_i"].mean(), b)
    ex = tnim.exhibition_diversity(df)
    assert ex["evenness"].between(0, 1 + 1e-9).all() and (ex.loc[ex.K == 1, "concentration"] == 1).all()
    assert tnim.ei_index(df)["EI"].dropna().between(-1, 1).all()
    assert tnim.ei_index(df, mode="composition")["EI"].between(-1, 1).all()
    br, G = tnim.bridge_role(df, min_shared=1)
    assert len(br) == G.number_of_nodes()
    assert (tnim.artist_integration(df, min_artists=5)["INT"] >= 1).all()
    assert tnim.partner_diversity(df)["DIV"].between(0, 100).all()
    assert -0.5 <= tnim.network_metrics(tnim.bipartite_graph(df), betweenness_k=100)["modularity"] <= 1


if __name__ == "__main__":
    test_tnim()
    print("ok")
