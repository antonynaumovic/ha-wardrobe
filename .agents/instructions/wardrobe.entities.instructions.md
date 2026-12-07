---
name: "Wardrobe Entities"
description: "How Items and Locations become entities: one select per Item, one count sensor per Location"
applyTo: "custom_components/wardrobe/select/**/*.py, custom_components/wardrobe/sensor/**/*.py, custom_components/wardrobe/entity/**/*.py, custom_components/wardrobe/entity_utils/**/*.py"
paths:
  - "custom_components/wardrobe/select/**/*.py"
  - "custom_components/wardrobe/sensor/**/*.py"
  - "custom_components/wardrobe/entity/**/*.py"
  - "custom_components/wardrobe/entity_utils/**/*.py"
---

# Wardrobe entities

Adds to `blueprint.entities` and `haci.entities`; it does not repeat them.

## The entity model

- **Every Item that is not Retired has exactly one `select` entity**: its options are the Location names, its current
  option is the Item's Location, and selecting an option Moves the Item. Do not add a second entity per Item, or a
  `sensor` in its place.
- **The unique ID is the Item's own ID**, and for a count sensor the Location's ID — never a name, which the user can
  change.
- **Retiring an Item removes its entity from the entity registry**; bringing it back re-creates it with the same unique
  ID. `entity_utils/sync.py` does both; do not leave a Retired Item's entity unavailable instead.
- **Moving an Item never changes its entity's area.** A Location's area describes the Location only.
- **All entities belong to the one Wardrobe device** made in `entity/base.py`.
- **The entity picture is the Photo's thumbnail at a signed address** (`entity_utils/photo_url.py`), because a dashboard
  `<img>` cannot send the login. Keep the signature long-lived and re-sign it only near expiry, so the state does not
  change on every write.
- **The Item name is user text**, so `_attr_name` is set from `catalogue.item_name()` and is not translated; every
  state attribute still needs a translated name in `en.json`.

Source: docs/development/decisions/20261205-select-entity-per-item.md
