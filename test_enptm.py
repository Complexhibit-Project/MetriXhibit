import numpy as np
import enptm
from synthetic_data import make_corpus

df = make_corpus(seed=1)


def test_enptm():
    M = enptm.metric_series(df, n_rep=5, seed=0)
    res = enptm.detect_transitions(M, n_perm=199)
    assert any(abs(c - 2013) <= 1 for c in res["regimes"]["first_window_of_new_regime"])
    flat = enptm.metric_series(make_corpus(seed=2, break_year=9999), n_rep=5, seed=0)
    assert enptm.segment(flat, n_perm=199).empty


if __name__ == "__main__":
    test_enptm()
    print("ok")
