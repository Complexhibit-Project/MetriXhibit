import numpy as np
import fansi
from synthetic_data import make_corpus

df = make_corpus(seed=1)


def test_fansi():
    fr = fansi.frequency(df)
    assert np.isclose(fr["f"].max(), fr["n"].max() / 14)
    assert (fansi.gaps(df)["delta"] >= 1).all()
    r2, r3 = fansi.retention(df, 2), fansi.retention(df, 3)
    assert (r3 <= r2).all()
    sp = fansi.structural_profile(fansi.coexhibition_graph(df[df.year < 2009]), betweenness_k=200)
    assert np.isclose(sp["ties_FF"] + sp["ties_MM"] + sp["ties_FM"], 1)
    score, parts = fansi.fansi_score(df[df.year < 2009], betweenness_k=200)
    assert 0.5 < score < 2


if __name__ == "__main__":
    test_fansi()
    print("ok")
