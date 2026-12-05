# Architecture Overview

This document describes the technical architecture of the Wardrobe custom integration for Home Assistant: a catalogue
of the clothes in a household, kept in Home Assistant's own storage, edited in a sidebar panel, and exposed as entities
and actions. Why it is built this way: [decision records](decisions/README.md). The words used here (Item, Location,
Move, Retire, Merge, Photo) are defined in [`CONTEXT.md`](../../CONTEXT.md).

## Directory Structure

```text
custom_components/wardrobe/
├── __init__.py              # Setup: actions and panel at component level; catalogue, photos, entities per entry
├── config_flow.py           # Discovery shim; the flow lives in config_flow_handler/
├── config_flow_handler/     # One confirm step, nothing to fill in; single_config_entry
├── const.py                 # DOMAIN, LOGGER
├── data.py                  # WardrobeData: the entry's runtime_data
├── diagnostics.py           # The catalogue, personal text redacted
├── catalogue/               # The source layer, in place of api/ — nothing is fetched
│   ├── catalogue.py         # WardrobeCatalogue: Locations, Items and their rules; notifies listeners on change
│   ├── lists.py             # The editable lists (type, subtype, pattern, fit, material, brand): add, rename, delete, Merge
│   ├── models.py            # Frozen dataclasses and enums, with their stored form
│   ├── naming.py            # The generated Item name
│   ├── defaults.py          # The lists a new catalogue starts with
│   ├── errors.py            # Refusals, each naming its translation key
│   ├── photos.py            # Photo files: shrink with Pillow, store, download, delete
│   └── store.py             # Persistence through Home Assistant's Store helper
├── coordinator/             # No polling: pushes every catalogue change to the entities
├── entity/                  # WardrobeEntity: the one Wardrobe device, unique ID = record ID
├── entity_utils/
│   ├── sync.py              # Adds and removes entities as Items and Locations come and go
│   └── photo_url.py         # The signed entity-picture address
├── select/item.py           # One select per non-Retired Item; choosing an option Moves it
├── sensor/location_count.py # One count sensor per Location
├── service_actions/         # move_item (entity service), move_all; registered in async_setup()
├── frontend/                # The panel and what it talks to
│   ├── panel.py             # Sidebar registration and the static path of the built script
│   ├── photo_view.py        # HTTP: upload or download a Photo, serve one to a logged-in user
│   ├── websocket/           # wardrobe/subscribe and every item/location/list command
│   └── wardrobe-panel.js    # Built from the repository root's frontend/ — committed, never edited
├── icons.json, services.yaml, manifest.json
└── translations/en.json

frontend/                    # The panel's TypeScript + Lit source, bundled by esbuild
```

## Core Components

### Catalogue

**Package:** `catalogue/`

`WardrobeCatalogue` holds every Location, Item and list entry in memory and enforces the rules: unique Location names,
a Subtype that belongs to its Type, no Move for a Retired Item, no deleting a Location or list entry that Items use.
A refused change raises a `WardrobeCatalogueError` subclass that names its translation key and placeholders, so the
same refusal reads the same in an action, a websocket reply and the panel.

Every change calls the registered listeners and schedules a delayed save to `.storage/wardrobe.catalogue`. The
catalogue knows nothing about entities or the panel.

### Coordinator

**Package:** `coordinator/`

There is nothing to poll. `WardrobeDataUpdateCoordinator` has no update interval; it listens to the catalogue and calls
`async_set_updated_data` on every change, so entities update the moment the catalogue does.

### Entities

**Packages:** `entity/`, `entity_utils/`, `select/`, `sensor/`

Entities read the catalogue through the coordinator. `entity_utils/sync.py` keeps one entity per record: it adds
entities for new Items and Locations and removes the registry entries of those that are gone or Retired. The rules of
the entity model live in `.agents/instructions/wardrobe.entities.instructions.md`.

### Panel

**Packages:** `frontend/` in the integration, and `frontend/` at the repository root

The panel subscribes with `wardrobe/subscribe` and receives the whole catalogue after every change; it changes the
catalogue only through `wardrobe/...` websocket commands and adds Photos through the HTTP view. Its source is built into
`custom_components/wardrobe/frontend/wardrobe-panel.js`, which is committed so installing needs no build tools.
The rules: `.agents/instructions/wardrobe.frontend.instructions.md`.

## Data Flow

```text
 Panel ──websocket──┐        Actions (move_item, move_all) ──┐       Item select (select_option) ──┐
                    ▼                                         ▼                                       ▼
              ┌───────────────────────── WardrobeCatalogue ─────────────────────────┐
              │ rules · in memory · listeners                                       │
              └──────┬───────────────────────┬───────────────────────────┬──────────┘
                     ▼                       ▼                           ▼
             Store (delayed save)    Coordinator → entities     wardrobe/subscribe → panel
```

## AI Agent Context

Agent-facing content is layered so each piece is loaded only when it is relevant:

| Layer                             | Loaded                      | Contains                                          |
| --------------------------------- | --------------------------- | ------------------------------------------------- |
| `AGENTS.md`                       | always                      | project identity, workflow rules, validation loop |
| `.agents/instructions/*.md`       | per touched file            | passive style rules for one file type             |
| `.agents/skills/*/SKILL.md`       | when a task matches         | active procedures for a specific kind of work     |
| `docs/development/`, `docs/user/` | when a human or agent reads | explanations, decisions, guides — this document   |

Style rules belong in `.agents/instructions/`, procedures belong in a skill, explanations belong in `docs/`.

One copy of each instruction file serves two agents: GitHub Copilot and VS Code match its `applyTo` glob string,
Claude Code matches the same patterns via `paths` (a YAML list, one pattern per item) and reaches the same files
through the `.claude/rules/instructions` symlink. Codex and OpenCode have no comparable file-triggered mechanism —
their nested `AGENTS.md` support keys off the working directory or the files read, not on file-type patterns — so
they rely on the root `AGENTS.md` plus the pointers each skill carries.

The skill catalogue, the symlink layout that makes one directory work for every agent vendor, and the rules for writing
a new skill are documented in [`.agents/skills/README.md`](../../.agents/skills/README.md).

For working with AI coding agents in this repository, see [`AI_AGENTS.md`](./AI_AGENTS.md).

## Key Design Decisions

Architectural and design decisions made during development are records in [decisions/](decisions/README.md).

## Extension Points

### Adding a field to an Item

1. Add it to `Item` in `catalogue/models.py`, with its stored form; `from_dict` must accept stored data without it.
2. Validate it in `WardrobeCatalogue._apply_item_fields` and add it to `ITEM_FIELDS`.
3. Show it as a state attribute in `select/item.py`, with its name in `en.json`.
4. Add it to the panel's `Item` type and the item dialog, and rebuild the bundle (`script/lint`).

### Adding a websocket command

Add it to the matching module in `frontend/websocket/`, wrapped in `catalogue_command`, and to that module's command
tuple; `async_register_websocket_commands` registers it.

## Working on the panel

```bash
npm --prefix frontend ci          # once; script/setup/bootstrap does this too
npm --prefix frontend run watch   # rebuild on every change while Home Assistant runs
script/lint                       # rebuilds the bundle; script/lint-check fails while it is stale
```

The panel's script address carries a hash of the bundle, which changes when the config entry loads — reload the entry
(`script/ha reload`) or restart Home Assistant to see a rebuilt panel.

## Testing Strategy

- **Catalogue:** unit tests in `tests/catalogue/` with a mocked Store, and Photo processing against real files.
- **Integration:** entities, actions, websocket commands, HTTP views and panel registration against a real Home
  Assistant test instance (`init_integration` in `tests/conftest.py`).
- **Panel:** type-checked by `tsc`; no automated UI tests.

## Dependencies

- `Pillow` (ships with Home Assistant, so the manifest must not list it) — shrinking Photos
- Home Assistant's `http`, `websocket_api` and `panel_custom` components
- Panel build: `lit`, `typescript`, `esbuild` (see `frontend/package.json`)
