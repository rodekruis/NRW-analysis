# NRW-analysis

A fork of [rodekruis/NRW](https://github.com/rodekruis/NRW) for one-off data analyses that support decisions about NRW, such as a spike or the choice of a threshold. Nothing in this repo is deployed.

For NRW itself, see its [README](../README.md).

## What goes where

- **Analyses** go in `data/analysis/<name>/`, each with its own `README.md`: the question, how to rerun it, and which data the committed results were made with. Open their PRs here, against `main`.
- **Pipeline, API and seed data changes** go to rodekruis/NRW first. They reach this repo when it is synced, never the other way round.

## Syncing with NRW

Sync `main` before starting a new analysis. Use **Sync fork** on the repo page, or locally:

```bash
git remote add upstream https://github.com/rodekruis/NRW.git  # once
git fetch upstream
git switch main && git merge upstream/main && git push
```

If the merge conflicts:

- **Outside `data/analysis/`:** take NRW's version.
- **`data/pyproject.toml`:** keep NRW's lines and add back the dev dependencies and `DEP004` ignores that the analyses need.
- **`data/uv.lock`:** take NRW's version, then run `uv lock` in `data/`.
- **`pyrightconfig.json`:** keep NRW's lines and add back `data/analysis` to `include` and the analysis paths to `exclude`.

After the merge, run the checks below. If an analysis no longer runs, fix or pin it as described in [data/analysis/AGENTS.md](../data/analysis/AGENTS.md).

## Differences from NRW

- **No CI:** GitHub disables workflows in a fork. Run the checks locally, in `data/`: `uv run python python-knip.py` and `uv run pytest pipelines/test/unit`.
- **Reviews:** no branch rules. Merge when the analysis is ready.
