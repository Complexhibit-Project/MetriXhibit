"""Runs ENPTM on SYNTHETIC data. Output values have no empirical meaning."""
import enptm
from synthetic_data import make_corpus

df = make_corpus(seed=1)

M = enptm.metric_series(df, n_rep=5)
res = enptm.detect_transitions(M, n_perm=499)
print(M.round(3))
print(res["jumps"].round(2))
print(res["regimes"])
