# Agent Instructions - Analysis

NRW-analysis is synced from the NRW repo. Keep analysis-specific changes in new files, so the sync does not conflict:

- Put everything under `data/analysis/`. Do not edit files that come from NRW, except `data/pyproject.toml` and `data/uv.lock` for dependencies, and `data/python-knip.py` (once, to include `analysis` in the checks).
- For analysis PRs, use [.github/pull_request_template.md](../../.github/pull_request_template.md) instead of `docs/pull_request_template.md`.
- After merge, link the analysis README on `main` from the description of the parent DevOps item. The README is the single place for the conclusion; do not copy it into DevOps.

## Folder per analysis

- Name the folder after the subject, in snake_case, without a date or hazard prefix (it is imported as a Python module). The date is in the README header block; the hazard is in the PR label.
- Results go in `results/`. Slide decks are tracked as Marp Markdown; PDF exports are ignored.

## README header block

Start each analysis README with this block, below the title:

```markdown
|            |                                                    |
| ---------- | -------------------------------------------------- |
| Status     | In progress / Concluded / Superseded by `<folder>` |
| Concluded  | YYYY-MM                                            |
| DevOps     | AB#<task> (task), AB#<parent> (parent item)        |
| Conclusion | One or two sentences                               |
| Follow-ups | PRs or DevOps items, or "None"                     |
```

## Merged analyses are frozen

A merged analysis records what was done at that time. Do not update it for later changes in shared code, dependencies or seed data, and do not fix lint in it unless the checks fail. To redo an analysis, add a new folder and mark the old one as superseded.
