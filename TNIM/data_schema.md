# Input table (TNIM)

The functions of this model take one long table with a row per participation of an actor in an exhibition.

| column | type | description |
|---|---|---|
| `exhibition_id` | string | exhibition identifier |
| `institution_id` | string | organising institution |
| `actor_id` | string | artist or curator identifier |
| `role` | string | `artist` or `curator` |
| `nationality` | string | country code; missing values are excluded |

Notes

- An exhibition with several organising institutions contributes one row per (institution, actor).
- Travelling exhibitions should carry one identifier per venue if each venue is to count as an event.
- The export query from the Complexhibit knowledge graph should be stored in this folder together with its execution date, so that every published figure can be regenerated.
