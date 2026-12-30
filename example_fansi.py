"""Runs FANSI on SYNTHETIC data. Output values have no empirical meaning."""
import fansi
from synthetic_data import make_corpus

df = make_corpus(seed=1)

print(fansi.persistence_summary(df).round(4))
print(fansi.structural_series(df[df.year <= 2010], betweenness_k=200).round(3))
score, parts = fansi.fansi_score(df[df.year <= 2008], betweenness_k=200)
print("provisional FANSI =", round(score, 3), parts)
