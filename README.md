# schema-to-ontology

Map six synthetic asset records from two CSV schemas into RDF, quarantine two ambiguous rows and query the result, with reproducible SHACL checks.

## Run

Python 3.10 or newer, in a fresh virtual environment:

```
python -m pip install -r requirements.txt
python reproduce.py
```

Results are written to `actual/` and checked against `expected/`. The run exits with an error if a check fails. A passing run prints:

```
{"input_rows": 6, "accepted_rows": 4, "quarantined_rows": 2, "distinct_assets": 3, "operational_assets": 2, "mapped_graph_conforms": true, "missing_site_conforms": false}
```

## Read more

- Walkthrough: https://thompsonaxiomata.com/resources/schema-to-ontology
- Docs: https://thompsonaxiomata.com/docs/ontology/validation-shacl
- Learn: https://learn.thompsonaxiomata.com/tracks/ontologies-and-knowledge-graphs/shacl-and-sparql-basics/

All data is invented for teaching. Scope, limits and provenance are in [README.txt](README.txt). MIT licensed; see [LICENSE.txt](LICENSE.txt).

Made by [Thompson Axiomata](https://thompsonaxiomata.com/).

## Verify saved results

After running `python reproduce.py`, run `python -m unittest -v` from the repository root. The tests compare the JSON outputs and the RDF graph by meaning, ignoring triple order and blank node labels against [the expected outputs](expected/). The runner checks SHACL outcomes separately because diagnostic wording can vary.
