# MetriXhibit

Indices and network models for the analysis of art exhibition ecosystems, developed in the **Complexhibit** project (PID2021-125037NB-I00, iArtHis_Lab, Universidad de Málaga). The repository documents the definition, implementation and conditions of use of each model, in continuity with the semantic infrastructure [OntoExhibit](https://github.com/Complexhibit-Project/OntoExhibit).

The models continue the line opened by the Loan Relevance Index Model (Rodríguez-Ortega, Suárez, Varona, "Counting is not Enough. Modelling Relevance in Art Exhibition Ecosystems", *Curator: The Museum Journal*, 63(4), 2020).

## Models

| model | question | status | documentation | code |
|---|---|---|---|---|
| **FANSI** — Female Artist Network Strength Index | Do women artists remain in the exhibition system, and in which structural position? | formalised, implemented; publication in press | [FANSI/README.md](FANSI/README.md) | `FANSI/fansi.py` |
| **TNIM** — Transnationality Network Index Model | How is transnationality, as distinct from internationality, structured in the exhibition network? | formalised, implemented; presented at HDH 2025 | [TNIM/README.md](TNIM/README.md) | `TNIM/tnim.py` |
| **ENPTM** — Exhibition Network Phase Transition Model | When does the exhibition network reorganise, and with which external factors do the changes coincide? | formalised, implemented, validated on synthetic data; empirical application pending | [ENPTM/README.md](ENPTM/README.md) | `ENPTM/enptm.py` |

## Structure

Each model is a self-contained package in its own folder: documentation, code, input schema, synthetic-data generator, example and tests.

```
FANSI/   README.md  fansi.py  data_schema.md  synthetic_data.py  example_fansi.py  test_fansi.py  requirements.txt  CITATION.cff
TNIM/    README.md  tnim.py   data_schema.md  synthetic_data.py  example_tnim.py   test_tnim.py   requirements.txt  CITATION.cff
ENPTM/   README.md  enptm.py  data_schema.md  synthetic_data.py  example_enptm.py  test_enptm.py  requirements.txt  CITATION.cff
```

## Use

From the folder of a model:

```
pip install -r requirements.txt
python test_fansi.py
python example_fansi.py
```

## Data

The repository contains no corpus data. `synthetic_data.py`, present in each folder, generates an artificial table used for tests and examples; its output has no empirical meaning.

## Authors

Nuria Rodríguez-Ortega (Universidad de Málaga, iArtHis_Lab) and Bárbara Romero Ferrón (Leuphana University of Lüneburg, iArtHis_Lab).

## Funding

Complexhibit, PID2021-125037NB-I00.
