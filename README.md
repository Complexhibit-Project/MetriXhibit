# FANSI — Female Artist Network Strength Index

**Status:** formalised; implemented in `fansi.py`; publication in press.
**Authors:** Bárbara Romero Ferrón (Leuphana University of Lüneburg), Nuria Rodríguez-Ortega (Universidad de Málaga).
**Source:** "Aparecer no es permanecer. Estudio de mujeres artistas en el ecosistema expositivo andaluz de 2010 a 2023" (in press). Earlier version presented at ADHO 2024; current version at the HDH conference (Valencia, 2025).

## 1. Purpose

Head counts (share of women among exhibited artists) do not show whether women are *integrated* in an exhibition system. A stable 35 % can be produced by a small core exhibiting again and again, or by a constant inflow of newcomers who never return. FANSI replaces the count with two questions:

1. **Persistence** — do women artists remain in the system over time?
2. **Structural position** — where do they sit in the network of co-exhibition, and with whom?

FANSI is therefore a *profile* (a set of indicators read together), not a single number. A provisional scalar summary is provided (section 4) and is marked as such.

## 2. Data

Long participation table, one row per (exhibition, actor):

| column | description |
|---|---|
| `exhibition_id` | exhibition identifier |
| `year` | opening year |
| `actor_id` | artist identifier |
| `role` | `artist` / `curator` |
| `gender` | gender value recorded in the knowledge graph |

Reference corpus: 12,536 exhibitions held in Andalusia, 2010–2023 ($T = 14$), 14,002 unique artists, 4,899 women (35 %). Source: Complexhibit Knowledge Graph (Exhibitium, Andalex and Complexhibit projects).

## 3. Definitions

### 3.1 Persistence block

**Frequency.** For artist $i$ with $n_i$ exhibitions in a corpus spanning $T$ years:

$$f_i = \frac{n_i}{T}$$

**Temporal distance.** For the ordered sequence of exhibition years of artist $i$:

$$\Delta_k = \text{year}_{k+1} - \text{year}_k$$

$\Delta$ measures gaps *inside the corpus*, not gaps in the artist's career.

**Retention.** Share of artists of gender $g$ present in at least $k$ distinct years ($Y_i$ = number of distinct years with an exhibition):

$$R_k(g) = \frac{|\{ i \in g : Y_i \ge k \}|}{|g|}$$

**Tail gap.** Ratio of the upper quantile of $f$ between genders, which locates the gap at the level of sustained continuity:

$$G_q = \frac{Q_q(f \mid F)}{Q_q(f \mid M)}, \qquad q = 0.90$$

### 3.2 Structural block

Networks are built per period (biennia in the source paper). Artists are linked when they appear in the same exhibition. On each network:

- **Centrality ratio** for a centrality $c$ (degree, betweenness, PageRank): $\rho_c = \bar{c}_F / \bar{c}_M$. Parity at 1.
- **Tie-type composition**: shares of woman–woman, man–man and mixed ties, $s_{FF} + s_{MM} + s_{FM} = 1$.
- **Homophily ratio** (added in this implementation): $h_{FF} = s_{FF} / p_F^2$, where $p_F$ is the share of women among nodes. Values above 1 mean more woman–woman ties than random mixing would produce.
- **Communities**: Louvain algorithm.

## 4. Provisional scalar summary

$$\text{FANSI} = \exp\left( \frac{1}{m} \sum_{j=1}^{m} \ln r_j \right)$$

where $r_j$ are female/male ratios of the selected components (default: $R_2$, $Q_{0.9}(f)$, mean degree centrality, mean betweenness). 1 = parity; below 1 = female disadvantage. **This aggregation is not part of the source paper.** It is offered as a starting point and must be validated by the authors before any value is reported.

## 5. Implementation

| indicator | function |
|---|---|
| $f_i$ | `fansi.frequency(df, T)` |
| $\Delta_k$ | `fansi.gaps(df, distinct_years=True)` |
| $R_k$ | `fansi.retention(df, k)` |
| persistence table by gender, with F/M ratios | `fansi.persistence_summary(df)` |
| co-exhibition network | `fansi.coexhibition_graph(df)` |
| centrality ratios, tie types, homophily | `fansi.structural_profile(G)` |
| series by period | `fansi.structural_series(df, period_years=2)` |
| provisional scalar | `fansi.fansi_score(df)` |

## 6. Reference values (Andalusia, 2010–2023)

Use these to check a re-implementation against the source paper.

| indicator | women | men |
|---|---|---|
| median $f$ | 0.0714 | 0.0714 |
| mean $f$ | 0.1228 | 0.1345 |
| $Q_{0.9}(f)$ | 0.2143 | 0.2857 |
| $R_2$ | 30.1 % | 34.5 % |
| $R_3$ | 15.5 % | 18.5 % |
| mean $\Delta$ (years) | 2.37 | 2.64 |

Degree-centrality ratio F/M: 0.824 in 2010–2011. Woman–woman ties: 10.7 % (2010–2011), 17.2 % (2018–2019). Man–man ties: 58.2 % (2010–2011), 45.6 % (2018–2019).

## 7. Conditions of use and limits

- **Binary gender variable.** The corpus records two values, assigned from available sources and not self-declared.
- **Corpus-bounded.** All measures describe presence in the observed ecosystem. An artist absent from the corpus may be exhibiting elsewhere.
- **Coverage.** 2020–2022 are affected by the pandemic in both production and data collection. A fall in the indicators in those years may partly reflect coverage.
- **$T$ dependence.** $f_i$ values are comparable only between corpora with the same time span.
- **Large collective exhibitions** generate many ties at once and inflate degree; `coexhibition_graph(max_size=...)` allows a sensitivity check.
- Betweenness on large networks can be approximated with `betweenness_k`.

## 8. Decisions pending confirmation by the authors

1. Whether $\Delta$ is computed between distinct years (default here, $\Delta \ge 1$) or between consecutive exhibitions ($\Delta \ge 0$).
2. Node set of the network used for the centrality ratios (artist projection here; the paper also mentions institutions and curators as nodes).
3. Formal definition of homophily used in the paper.
4. Whether a scalar FANSI is to be published, and with which components.

## Files in this folder

| file | content |
|---|---|
| `README.md` | definition, implementation and conditions of use of the model |
| `fansi.py` | implementation (self-contained module) |
| `data_schema.md` | input table expected by the functions |
| `synthetic_data.py` | generator of artificial data for tests and examples (no empirical meaning) |
| `example_fansi.py` | example run on synthetic data |
| `test_fansi.py` | checks of the module |
| `requirements.txt` | Python dependencies |

Run from this folder: `pip install -r requirements.txt`, then `python test_fansi.py` and `python example_fansi.py`.
