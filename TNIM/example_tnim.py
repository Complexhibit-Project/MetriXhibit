"""Runs TNIM on SYNTHETIC data. Output values have no empirical meaning."""
import tnim
from synthetic_data import make_corpus

df = make_corpus(seed=1)

print("beta =", round(tnim.beta_global(df), 4))
print(tnim.coverage(df).head().round(3))
print(tnim.diversification(df).head().round(3))
print(tnim.ei_index(df).head().round(3))
print(tnim.bridge_role(df, min_shared=8)[0].head().round(4))
print(tnim.artist_integration(df, min_artists=30).head().round(3))
