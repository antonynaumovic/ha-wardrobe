---
id: 20261205-select-entity-per-item
status: accepted
rule: .agents/instructions/wardrobe.entities.instructions.md
---

# One `select` entity per Item, its value the Item's Location

## Context

Items live in the integration's own storage and are browsed in the custom panel, so they do not strictly need
entities. Entities do add something the panel cannot: the Item shows up on dashboards, in automations and in
Home Assistant's history and logbook. The catalogue is 50 to 100 Items, small enough that one entity each does not
flood the entity list.

## Decision

Each Item that is not Retired has exactly one `select` entity. Its options are the Location names and its current
option is the Item's Location, so selecting an option is a Move. The entity's picture is the Item's Photo. Type,
Subtype, Owner, colours, Pattern, Fit, Size and when it was last Moved are state attributes. The unique ID is the
Item's own ID, generated when the Item is created, never its name.

All Item entities and the per-Location count sensors belong to one Wardrobe device. Moving an Item never changes its
entity's area. Retiring an Item removes its entity from the entity registry, and un-retiring it brings the entity
back with the same unique ID.

## Considered options

**No Item entities**, only count sensors per Location. This was the leaner option, but nothing could be done with
an Item outside the panel.

**A read-only `sensor` per Item.** It has the same cost as `select` without letting a dashboard or automation Move
the Item.

## Consequences

- Location names must be unique, because they are the select's options. Adding, renaming or deleting a Location
  changes the options of every Item entity.
- Entity IDs derived from Item names are what dashboards and automations will refer to, so changing this entity
  model later is a breaking change.
- Home Assistant's recorder keeps only about ten days of history by default, so the "last Moved" date is stored with
  the Item, not taken from the recorder.
