# E2E Tests (Playwright)

## Test Structure

- `nrw/setup/` — runs once before all specs: one database reset for every country any scenario needs
- `nrw/scenarios.ts` — named database states (countries, mock scenario, view time) and the expected values specs assert on
- `nrw/fixtures.ts` — `test` with the `nrwPage` fixture, and `useScenario()`
- `nrw/pages/NrwPage.ts` — page object: navigation, and composes the components
- `nrw/pages/components/` — locators and actions per screen region (events panel, event detail, exposed admin areas, map, layer panel, notices)
- `nrw/helpers/` — API utilities (reset, mock, events, view time) and enums
- `nrw/tests/` — specs, one per user flow

## Conventions

### One spec file per user flow

Name spec files after what the user does (`EventSelection`, `ExposedAdminAreas`), not after a region of the screen or a data scenario. A flow usually changes several regions at once (e.g. drilling down updates the event card, the map and the URL), so a test may assert on any of them.

### Multi-step flows

A test with one action uses `// Arrange`, `// Act`, `// Assert`. A flow with several act/assert rounds uses one `test.step()` per round instead, named after what the user does. Keep one flow per test; never rely on state left by another test.

### Scenarios

The database is reset once per run, in `nrw/setup/`. Each spec calls `useScenario()` at the highest level that shares the same state. It loads the scenario's events with `mockDb()` and pins "now" for the API and the browser.

- State the scenario explicitly in every spec — including `noEvents` — so a spec never depends on what ran before it.
- Add a new scenario to `nrw/scenarios.ts`, including the countries it needs (they are added to the reset automatically).
- Keep expected data (event names, exposed admin areas, numbers) in `nrw/scenarios.ts`, never inline in specs. The mock data doubles as demo data and changes over time.

### Locators

Use role and accessible name (`getByRole`, `getByText`). For visual state without an ARIA equivalent, such as hover, use a `data-` attribute (`[data-hovered]`). Do not use CSS-module class names: they are generated and change with styling. Only third-party class names (e.g. Mapbox's `.mapboxgl-canvas`) are acceptable.

If an element has no usable role or name, add one in go-web-app (e.g. `aria-labelledby` an existing heading) rather than falling back to a class name. Keep all locators in `nrw/pages/components/`.

### Screenshot assertions

The map is a canvas, so screenshots are the only way to check what it draws.

- Put a screenshot in its own test, tagged with `visualTest` (`@visual`), in the spec of the flow it captures — not at the end of a functional test. A design change then fails only the screenshot test.
- Scope screenshots to the map element by default; assert everything else functionally.
- Keep full-page screenshots to the few states that guard the overall layout (currently "all events" and "event opened"). Every frontend design change breaks them, so do not add more lightly.
- To check an exported PDF, render its pages with `renderPdfPages()` (`nrw/helpers/pdf.ts`) and screenshot those. Open the event by link, not by clicking: a click animates the map zoom, and the export captures the map only once.

Reference screenshots are committed under `__screenshots__/`. Run `npm run test:update-snapshots` to regenerate all baselines after intentional UI changes (see the README for per-file and per-test updates).
