# table-tactics-zone

Prototype toolkit for dynamically experimenting with army lists. The implementation follows the guidance in `InitialPlan.md` and provides:

* Deterministic scenario bundles with an event log and master RNG seed.
* Sandbox actions for movement, attacking, and phase transitions.
* Probability previews for attacks with sampleable damage distributions.
* Serialization helpers and a small CLI for creating and simulating demo bundles.

## Getting started

### Create a demo scenario

```bash
python -m table_tactics.cli bundle.json --demo
```

### Simulate a turn against a saved bundle

```bash
python -m table_tactics.cli bundle.json --simulate
```

The CLI will update the bundle with the resulting event log and print the bundle JSON to stdout.

## Running tests

```bash
pytest
```
