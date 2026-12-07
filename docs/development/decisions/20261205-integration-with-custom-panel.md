---
id: 20261205-integration-with-custom-panel
status: accepted
rule: .agents/instructions/wardrobe.frontend.instructions.md
---

# Build a custom integration with its own sidebar panel, not an add-on

## Context

The wardrobe catalogue is mainly something to browse and edit: Items with Photos, Locations, editable lists and later
an outfit builder. A screen like that is more than Home Assistant's config flows and dashboards can offer. The usual
answer is an add-on with its own web app. That would also need a separate integration to give Home Assistant entities
and actions, and add-ons only run on Home Assistant OS and Supervised installs.

## Decision

One custom integration, domain `wardrobe`, holds the whole catalogue. It keeps its data in Home Assistant's own
storage and its Photos in a folder in the config directory, so both are included in normal backups. Photos are served
only to logged-in users. The browsing and editing screen is a custom sidebar panel in TypeScript and Lit, the same
stack as the Home Assistant frontend. Its built output is committed in a `frontend/` package inside the integration,
so installing needs no build tools.

The catalogue is about 100 Items, which fits Home Assistant's storage easily. One codebase then covers the data, the
entities, the actions and the screen, on every kind of install.

## Considered options

**An add-on with its own web app.** It allows any web stack and a real database. It was rejected because it means two
codebases once entities are wanted, it does not run on Core or Container installs, and it needs a separate backup
story.

**An add-on plus a small integration.** This gets the best of both, at twice the maintenance.

## Consequences

- The integration has a `frontend/` package, an approved addition to the package list in `AGENTS.md`.
- A frontend build step becomes part of development and of the release.
- The panel talks to the integration over Home Assistant's websocket API, so every operation the panel needs is a
  websocket command that has to be maintained.
