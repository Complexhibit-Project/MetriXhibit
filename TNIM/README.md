# TNIM — Transnationality Network Index Model

**Status:** formalised; implemented in `tnim.py`.
**Authors:** Nuria Rodríguez-Ortega (UMA – iArtHis_Lab), Bárbara Romero Ferrón (Leuphana University – iArtHis_Lab).
**Source:** "Cartografías entrelazadas: modelar la transnacionalidad en el ecosistema expositivo español (2000-2023) mediante análisis de redes", HDH conference (Valencia, 2025).

## 1. Purpose

*Internationality* is the presence of foreign artists inside a national frame: volume and variety. *Transnationality* is the web of relations that makes that presence possible and reshapes it: structure and connection. Counting foreign artists is necessary and insufficient. TNIM measures how nationalities are combined, who mediates, and how far international artists circulate through the system.

## 2. Data and network

- Source: Expofinder DB / Complexhibit Knowledge Graph (OntoExhibit).
- Period: January 2000 – December 2023. Universe: 570 museums and art centres.
- Bipartite graph: actors (artists, curators) – institutions; projections by co-appearance in exhibitions.
- Links with frequency below 2 are removed; links are weighted by number of collaborations.
- Processing: Python / NetworkX. Visualisation: Gephi.

Input table columns: `exhibition_id`, `institution_id`, `actor_id`, `role`, `nationality`. An artist is *international* when the nationality is known and differs from the home country (`home="ES"`).

## 3. Established network metrics

| metric | reading in TNIM |
|---|---|
| Degree centrality | visibility hubs |
| Betweenness centrality | bridges between communities; summed by nationality to identify broker nationalities |
| Modularity (Louvain, resolution 1) | mixed communities of actors and institutions |
| E–I index | balance of hetero-national (E) and homo-national (I) ties, from −1 to +1 |
| Shannon entropy, Simpson diversity | richness and balance of nationalities |
| Motif analysis | hetero-national triangles, bridge quadrangles |

$$EI = \frac{E - I}{E + I}$$

## 4. Indices designed in the project

Notation: $\mathcal{I}$ institutions; $\mathcal{A}^{int}$ international artists; $\mathcal{A}^{int}_i$ international artists exhibited by institution $i$; $\mathcal{L}$ distinct institution–international artist links.

### 4.1 β index of international coverage

System level (bipartite density, after Boccaletti et al. 2006):

$$\beta = \frac{|\mathcal{L}|}{|\mathcal{I}| \cdot |\mathcal{A}^{int}|}$$

Institution level:

$$\beta_i = \frac{|\mathcal{A}^{int}_i|}{|\mathcal{A}^{int}|}$$

By construction $\beta$ is the mean of $\beta_i$ over the institutions in the denominator. A low $\beta$ indicates a selective network in which international openness depends on a few lever institutions. Coverage score, with $N_i$ the number of distinct international nationalities at $i$ and $\tilde{x}$ a min–max normalisation:

$$COV_i = 100 \cdot \frac{\tilde{\beta}_i + \tilde{N}_i}{2}$$

### 4.2 Nationality concentration index

For exhibition $e$, with $p_k$ the share of nationality $k$ among its international artists and $K_e$ the number of international nationalities:

$$H_e = -\sum_k p_k \ln p_k, \qquad J_e = \frac{H_e}{\ln K_e}, \qquad D_e = 1 - \sum_k p_k^2$$

$$CI_e = (1 - J_e) \cdot \max_k p_k$$

with $J_e = 0$ when $K_e = 1$. For institution $i$: mean evenness $\bar{J}_i$, share of mixed exhibitions ($K_e \ge 2$) and mean concentration $\overline{CI}_i$. High $\bar{J}$ with many mixed exhibitions indicates diverse internationality; low values indicate internationality concentrated on one or very few nationalities. Coverage is not breadth: an institution can reach many international artists and still combine few nationalities in each exhibition.

### 4.3 Bridge indicator (BR)

Institution–institution projection $P$ in which $i$ and $j$ are linked when they share international nationalities. With $\sigma_{st}$ the number of shortest paths between $s$ and $t$, and $\sigma_{st}(i)$ those passing through $i$:

$$BR_i = \sum_{s \ne i \ne t} \frac{\sigma_{st}(i)}{\sigma_{st}}$$

A high BR identifies an institution that connects blocks of institutions sharing few nationalities with each other. It measures necessity of passage, not similarity.

### 4.4 Artist integration measure

With $n_a$ the number of institutions in which international artist $a$ exhibits:

$$INT_i = \frac{1}{|\mathcal{A}^{int}_i|} \sum_{a \in \mathcal{A}^{int}_i} n_a$$

computed for institutions with at least 30 international artists. High values: the institution's international artists circulate through the system. Low values: one-off or encapsulated presence.

### 4.5 Nationality-level indices

- **Coverage** $\beta_{nat} = |\mathcal{I}_{nat}| / |\mathcal{I}|$, with a 0–100 score combining number of institutions and of exhibitions.
- **Partner diversity (DIV)**: evenness and maximum share of the distribution of nationalities with which a nationality co-appears. High DIV: varied co-appearance. Low DIV: encapsulation.

## 5. Implementation

| index | function |
|---|---|
| $\beta$ | `tnim.beta_global(df, universe="all" or "international")` |
| $\beta_i$, $N_i$, $COV_i$ | `tnim.coverage(df)` |
| $H_e$, $J_e$, $D_e$, $CI_e$ | `tnim.exhibition_diversity(df)` |
| $\bar{J}_i$, % mixed, $\overline{CI}_i$ | `tnim.diversification(df)` |
| E–I | `tnim.ei_index(df, mode="pairs" or "composition")` |
| BR | `tnim.bridge_role(df, min_shared=1)` |
| $INT_i$ | `tnim.artist_integration(df, min_artists=30)` |
| $\beta_{nat}$, $COV_{nat}$ | `tnim.nationality_coverage(df)` |
| DIV | `tnim.partner_diversity(df)` |
| bipartite graph (frequency filter) | `tnim.bipartite_graph(df, min_weight=2)` |
| degree, betweenness, Louvain, betweenness by nationality | `tnim.network_metrics(G)` |

Motif analysis is not implemented in this version.

## 6. Reference values (Spain, 2000–2023, provisional results presented in Valencia)

- 46 % of represented artists are Spanish. United States 7 %, France 6 %, Italy 4 %.
- Regional distribution of international presence in the eleven institutions tabulated: Europe 77.5 %, United States 9.1 %, Latin America and the Caribbean 8.8 %, Asia 2.2 %, Africa 1.4 %.
- $\beta$: two values were presented, 0.004 (440 institutions × 7,453 international artists) and 0.0106. See section 8.
- Museo Reina Sofía leads in volume and diversity; MUSAC leads in BR, with Reina Sofía second.
- The United States is both the most represented foreign nationality and the one with the highest summed betweenness.
- Most institutions show a low E–I.

## 7. Conditions of use and limits

- The unit of analysis remains the geopolitical nationality, which homogenises cultural identities.
- The corpus is centred on large institutions; medium and small galleries and independent spaces are under-represented.
- Annual snapshots do not capture short-term variation.
- Records with unknown nationality are excluded, which can underestimate some countries.
- Betweenness summed by nationality grows with the number of artists; normalise by number of artists to separate position from size.
- Results labelled provisional in the conference presentation remain provisional.

## 8. Decisions pending confirmation by the authors

1. **Denominator of $\beta$**: which institution universe (570, 440, or institutions with at least one international artist) and which link set produce 0.004 and 0.0106. One definition has to be fixed.
2. **Normalisation in COV scores**: min–max is assumed here.
3. **E–I**: pairs of co-appearing artists (definition in the metrics table) or composition of the institution's artists, local versus foreign (axis of the E–I/size plot). Both are implemented.
4. **BR**: minimum number of shared nationalities for a link, and link weight. With a threshold of one shared nationality the projection approaches a complete graph and betweenness loses discriminating power; the threshold used for the published ranking must be documented.
5. **Concentration index**: aggregation to institution level (mean of per-exhibition values assumed).
6. **DIV score**: exact combination of evenness and maximum share (mean of $J$ and $1 - \max p$ assumed).
7. **Motifs**: operational definition of the configurations counted.

## Files in this folder

| file | content |
|---|---|
| `README.md` | definition, implementation and conditions of use of the model |
| `tnim.py` | implementation (self-contained module) |
| `data_schema.md` | input table expected by the functions |
| `synthetic_data.py` | generator of artificial data for tests and examples (no empirical meaning) |
| `example_tnim.py` | example run on synthetic data |
| `test_tnim.py` | checks of the module |
| `requirements.txt` | Python dependencies |

Run from this folder: `pip install -r requirements.txt`, then `python test_tnim.py` and `python example_tnim.py`.
