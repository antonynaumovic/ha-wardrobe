# Configuration Reference

Wardrobe has no settings to configure: setup is a single confirmation, and everything else happens on the
**Wardrobe** page in the sidebar. This page describes what the integration creates and how to use it from dashboards
and automations.

## Entities

All entities belong to the **Wardrobe** device.

### Item — `select`

One for every item that is not retired, named after the item. Its **state** is the name of the item's location, and its
**options** are every location's name, so selecting an option moves the item. Its **picture** is the item's photo.

| Attribute        | Meaning                                                    |
| ---------------- | ---------------------------------------------------------- |
| `type`           | The type, such as `Shirt`                                  |
| `subtype`        | The subtype, such as `Oxford`, or empty                    |
| `main_colour`    | One of the palette colours, such as `navy` or `light_blue` |
| `accent_colours` | A list of palette colours                                  |
| `pattern`        | The pattern, or empty for plain                            |
| `fit`            | The fit, or empty                                          |
| `material`       | The material, such as `Cotton`, or empty                   |
| `brand`          | The brand, or empty                                        |
| `size`           | The size as typed                                          |
| `owner`          | The owner's person entity, such as `person.alex`, or empty |
| `last_moved`     | When the item last moved, as an ISO date and time          |

Renaming an item renames its entity's display name; the entity ID stays the same. Retiring an item removes its
entity; bringing it back creates it again with the same unique ID. Home Assistant then restores the old entity ID,
unless something else has taken it, along with the history recorded under it and anything you changed in the entity's
own settings, such as its name, icon or area.

Moving an item never changes the entity's area.

### Location count — `sensor`

One for every location, named after it, counting the items in it. Its attribute `kind` is the location's kind
(`wardrobe`, `drawer`, `shelf`, `laundry`, `away` or `other`).

## Actions

### `wardrobe.move_item`

Moves the targeted items to a location, given by its name.

| Field      | Required | Description              |
| ---------- | -------- | ------------------------ |
| `location` | yes      | The name of the location |

```yaml
action: wardrobe.move_item
target:
  entity_id:
    - select.wardrobe_navy_striped_oxford
    - select.wardrobe_black_jeans
data:
  location: Laundry
```

Selecting an option on the item's `select` (`select.select_option`) does the same for one item.

### `wardrobe.move_all`

Moves everything in one location to another, and returns how many items moved (`moved`).

| Field           | Required | Description                       |
| --------------- | -------- | --------------------------------- |
| `from_location` | yes      | The name of the location to empty |
| `to_location`   | yes      | The name of the location to fill  |

```yaml
action: wardrobe.move_all
data:
  from_location: Laundry
  to_location: Bedroom wardrobe
response_variable: result
```

Both actions refuse a location name that does not exist, and a retired item cannot be moved.

## Photos

Photos are shrunk to at most 1600 pixels on their longer side, with a 400-pixel thumbnail, and stored as JPEG files in
`wardrobe/photos/` inside your Home Assistant configuration folder. They are only served to logged-in users; the
entity picture uses a signed address that stays valid for 30 days and is renewed automatically.

An upload may be up to 15 MB. A web address must be on the public internet and reachable over IPv4: Home Assistant refuses to fetch a photo
from your home network, so that no user can make it call your devices. A photo no item uses any more is deleted about
a day later.

## Backups

The catalogue is stored in Home Assistant's own storage (`.storage/wardrobe.catalogue`) and the photos in the
configuration folder, so a normal Home Assistant backup includes both.

## Diagnostic Data

**Settings** → **Devices & Services** → **Wardrobe** → ⋮ → **Download diagnostics** downloads the whole catalogue —
locations, items and lists — with owners, names, sizes and areas removed. Attach it to an issue report.

## Troubleshooting

### The Wardrobe page is missing from the sidebar

The page is only there while the integration is loaded. Check **Settings** → **Devices & Services** → **Wardrobe**; if
it failed to load, the reason is shown there and in the log.

### Enable debug logging

```yaml
logger:
  logs:
    custom_components.wardrobe: debug
```

## Related Documentation

- [Getting Started](GETTING_STARTED.md)
- [Examples](EXAMPLES.md)
