# ENPTM — Exhibition Network Phase Transition Model

**Status:** formalised and implemented in `enptm.py`; validated on synthetic data only. **Application to the Expofinder corpus (2007–2020) is pending**; no empirical result is reported in this document.

## 1. Purpose

ENPTM identifies the moments at which the Spanish exhibition network reorganises its structure, and relates them to the external factors (economic, political, institutional) that perturb the system. It answers three questions:

1. Does the network pass through distinct structural regimes between 2007 and 2020?
2. When does each regime begin, and which structural properties change?
3. Do the changes coincide with documented external shocks?

## 2. Conceptual frame

In statistical physics a phase transition is a qualitative change in the macroscopic state of a system when a control parameter crosses a critical value, observed through an order parameter. The model transfers this vocabulary to the exhibition ecosystem under explicit conditions:

| concept | operationalisation in ENPTM |
|---|---|
| State of the system | vector of structural metrics of the network in a time window |
| Order parameters | share of nodes in the giant component $S$ (global connectivity) and modularity $Q$ (segmentation into communities) |
| Control parameters | mean degree of actors $\langle k \rangle$ and Molloy–Reed ratio $\kappa$ (internal); external covariates (exogenous) |
| Phase / regime | interval in which the state vector fluctuates around a stable level |
| Transition | abrupt and persistent change of level in the state vector |

With fourteen annual observations, criticality in the strict sense (divergence, scaling) cannot be tested. What ENPTM detects are **structural regime shifts**; "phase transition" is used in this operational sense, and the documentation of any result should say so.

## 3. Formal definition

### 3.1 Temporal network

The period is divided into windows $w_1, \dots, w_n$ of width $\omega$ and step $s$ (annual by default). For each window, $G_t = (\mathcal{I}_t \cup \mathcal{A}_t, E_t)$ is the bipartite graph linking institutions and actors (artists, curators) that share an exhibition opened in $w_t$.

### 3.2 Control of corpus size

Most network metrics depend on the number of exhibitions recorded. A year with fewer records would look structurally different for that reason alone, and a change in data-collection intensity would be read as a transition. Each window is therefore **rarefied**: $m$ exhibitions are drawn without replacement ($m$ = the minimum number of exhibitions in any window), metrics are computed, and the procedure is repeated $R$ times and averaged. The raw number of exhibitions per window is kept as a separate descriptor.

### 3.3 State vector

$$\mathbf{x}_t = (x_{t,1}, \dots, x_{t,p})$$

| metric | definition | what a change means |
|---|---|---|
| `density` | $\lvert E_t\rvert / (\lvert\mathcal{I}_t\rvert \cdot \lvert\mathcal{A}_t\rvert)$ | thinning or thickening of institution–actor relations |
| `mean_degree_actor` | $\lvert E_t\rvert / \lvert\mathcal{A}_t\rvert$ | circulation of actors between institutions |
| `kappa` | $\langle k^2 \rangle / \langle k \rangle$ | heterogeneity of connectivity; a giant component is expected when $\kappa > 2$ |
| `gcc` | share of nodes in the largest connected component, $S$ | integration or fragmentation of the system |
| `modularity` | $Q$ of the Louvain partition | closure into communities |
| `gini_inst_degree` | Gini coefficient of institution degree | concentration of activity in few institutions |
| `inst_clustering` | mean clustering of the institution projection | local cohesion between institutions sharing actors |
| `actor_reuse` | share of actors linked to two or more institutions | size of the connective population |
| `actor_turnover` | $1 - \lvert\mathcal{A}_t \cap \mathcal{A}_{t-1}\rvert / \lvert\mathcal{A}_t \cup \mathcal{A}_{t-1}\rvert$ | renewal of the population of actors |

### 3.4 Detection

Two complementary detectors are applied to the series $\mathbf{x}_1, \dots, \mathbf{x}_n$.

**(a) Change score: abrupt jumps.** With $d_{t,j} = x_{t,j} - x_{t-1,j}$:

$$z_{t,j} = \frac{d_{t,j} - \operatorname{med}_t(d_{t,j})}{\max\left(1.4826 \cdot \operatorname{MAD}_t(d_{t,j}),\ 0.5\, \sigma(d_{\cdot,j})\right)}, \qquad C_t = \sqrt{\frac{1}{p} \sum_{j=1}^{p} z_{t,j}^2}$$

A window is flagged when $C_t > \theta$ (default $\theta = 3$). The $z_{t,j}$ identify which metrics drive the jump.

**(b) Segmentation: regime shifts.** After standardising each metric, the split point $\tau$ is the one maximising the share of variance explained by dividing the series in two segments:

$$g(\tau) = 1 - \frac{\sum_{t < \tau} \lVert \mathbf{x}_t - \bar{\mathbf{x}}_{<\tau} \rVert^2 + \sum_{t \ge \tau} \lVert \mathbf{x}_t - \bar{\mathbf{x}}_{\ge\tau} \rVert^2}{\sum_t \lVert \mathbf{x}_t - \bar{\mathbf{x}} \rVert^2}$$

The split is accepted when $\max_\tau g(\tau)$ exceeds the distribution obtained by permuting the order of the windows ($p \le \alpha$). The procedure is then repeated inside each segment (binary segmentation).

A transition is reported with most confidence when both detectors agree.

### 3.5 Percolation reading

Plotting $S_t$ against $\langle k \rangle_t$ and $\kappa_t$ places each year in a connectivity diagram and shows whether the system approaches or moves away from the fragmentation threshold. This is the link between the detected shifts and the phase-transition vocabulary.

### 3.6 Early-warning indicators (exploratory)

Rolling variance and lag-1 autocorrelation of an order parameter. Rising values before a shift are compatible with critical slowing down. With annual data the rolling window leaves very few points, so this output is descriptive.

### 3.7 Relation with external factors

1. **Event alignment.** A table of dated external events (`date`, `label`, `type`: economic, political, institutional, health) is prepared *before* running the detection and matched with the detected transitions within a tolerance. The table is an input of the model and has to be documented with sources.
2. **Covariate association.** Spearman correlation between first differences of each metric and of each external series (for example public expenditure on culture, GDP, number of active institutions), with the covariate leading by 0 to $L$ windows.

Both steps establish temporal coincidence. They do not establish causation.

## 4. Implementation

| step | function |
|---|---|
| state vector of one window | `enptm.snapshot_metrics(d)` |
| rarefied series of state vectors | `enptm.metric_series(df, time_col="year", width=1, step=1, rarefy=True, n_rep=20)` |
| change score and $z$ matrix | `enptm.change_score(M)` |
| segmentation with permutation test | `enptm.segment(M, min_size=2, n_perm=999, alpha=0.05)` |
| both detectors | `enptm.detect_transitions(M, threshold=3.0)` |
| early-warning indicators | `enptm.early_warning(M, metric, window=5)` |
| event alignment | `enptm.align_events(transitions, events, tolerance=1)` |
| covariate association | `enptm.covariate_association(M, covariates, max_lag=2)` |

Input table columns: `exhibition_id`, `institution_id`, `actor_id`, and a numeric time column.

## 5. Validation on synthetic data

A synthetic corpus (40 institutions, 1,500 artists, 250 exhibitions per year, 2007–2020) was generated with a planted change: from a given year, institutions draw artists mostly from their own community. No real data are involved.

| scenario | runs | segmentation locates the change within ±1 year | spurious regimes | change-score peak on the exact year |
|---|---|---|---|---|
| no change planted | 20 | — | 0 runs with any regime detected | maximum $C_t$ between 2.0 (median) and 2.6 |
| moderate change (`strength=0.03`) | 12 | 9 | 0 | 7 |
| strong change (`strength=0.005`) | 12 | 11 | 2 | 7 |

Reading: with fourteen annual windows the segmentation detector did not produce false regimes in the null runs and recovers a moderate change in most runs, but not all; the change score alone is less reliable for locating the year. The maximum $C_t$ observed without any change stays below the default threshold of 3.

## 6. Conditions of use and limits

- **Short series.** Fourteen annual points give low statistical power and allow at most a few regimes. Sub-annual sliding windows (for example 24 months stepping by 6) increase resolution, but overlapping windows are autocorrelated and the permutation test then overstates significance; use non-overlapping windows for testing and overlapping ones for description.
- **Coverage.** Rarefaction controls for the number of exhibitions recorded, not for changes in *which* institutions are monitored. A stable panel of institutions present throughout the period should be used as a robustness check.
- **Edge years.** Changes in the first or last `min_size` windows cannot be detected by segmentation. A shock in 2020, the last year of the period, can appear only in the change score.
- **Stochastic components.** Louvain and rarefaction depend on the seed; report the seed and the number of replicates.
- **Interpretation.** A detected shift is a statistical statement about network structure. Its historical meaning requires the qualitative reading of the events table.

## 7. Protocol for the application to Expofinder (2007–2020)

1. Export the participation table from the knowledge graph (see `data_schema.md`).
2. Fix and document the events table and covariates before running the detection.
3. Run `metric_series` with rarefaction; record $m$, $R$ and the seed.
4. Run `detect_transitions`; report the change score, the $z$ matrix and the accepted regimes with their $p$-values.
5. Repeat with a stable panel of institutions and with biennial windows; keep only transitions that survive.
6. Align with events and covariates; write the interpretation.

## 8. References

- Blondel, V. D., Guillaume, J.-L., Lambiotte, R., Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics*, P10008.
- Boccaletti, S., Latora, V., Moreno, Y., Chavez, M., Hwang, D.-U. (2006). Complex networks: structure and dynamics. *Physics Reports*, 424.
- Molloy, M., Reed, B. (1995). A critical point for random graphs with a given degree sequence. *Random Structures & Algorithms*, 6.
- Scheffer, M. et al. (2009). Early-warning signals for critical transitions. *Nature*, 461.
- Truong, C., Oudre, L., Vayatis, N. (2020). Selective review of offline change point detection methods. *Signal Processing*, 167.
- Znaidi, M. R. et al. (2023). A unified approach of detecting phase transition in time-varying complex networks. *Scientific Reports*, 13, 17948.

## Files in this folder

| file | content |
|---|---|
| `README.md` | definition, implementation and conditions of use of the model |
| `enptm.py` | implementation (self-contained module) |
| `data_schema.md` | input table expected by the functions |
| `synthetic_data.py` | generator of artificial data for tests and examples (no empirical meaning) |
| `example_enptm.py` | example run on synthetic data |
| `test_enptm.py` | checks of the module |
| `requirements.txt` | Python dependencies |

Run from this folder: `pip install -r requirements.txt`, then `python test_enptm.py` and `python example_enptm.py`.
