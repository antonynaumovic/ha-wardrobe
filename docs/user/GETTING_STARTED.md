# Getting Started with Wardrobe

Wardrobe keeps a catalogue of the clothes in your home: what each piece is, what it looks like, and where it is right
now. You browse and edit it on a **Wardrobe** page in Home Assistant's sidebar.

## Prerequisites

- Home Assistant 2026.11 or newer
- Nothing else: Wardrobe talks to no device or online service

## Installation

### Via the Marketplace (recommended)

1. In Home Assistant, go to **Settings** → **Marketplace**.
2. Find **Wardrobe** (or add this repository, `antonynaumovic/ha-wardrobe`) and select **Download**.

It loads straight away, without a restart.

### Manual Installation

1. Download the `custom_components/wardrobe/` folder from this repository.
2. Copy it into the `custom_components/` folder of your Home Assistant configuration.
3. Restart Home Assistant.

## Initial Setup

1. Go to **Settings** → **Devices & Services** → **Add Integration**.
2. Search for **Wardrobe** and confirm. There is nothing to fill in.

**Wardrobe** now appears in the sidebar for everyone who can log in. One Home Assistant holds one catalogue, so the
integration can be added only once.

## Your First Clothes

### 1. Add locations

Open **Wardrobe** → **Locations** → **Add location**. A location is anywhere clothes can be:

| Kind     | For example                           |
| -------- | ------------------------------------- |
| Wardrobe | the bedroom wardrobe, a coat rack     |
| Drawer   | a chest of drawers, a sock drawer     |
| Shelf    | a shelf in a cupboard                 |
| Laundry  | the laundry basket, the washing line  |
| Away     | lent to someone, packed in a suitcase |
| Other    | anywhere else                         |

Names must be unique, because automations and the entities refer to locations by name. You can also give a location
the Home Assistant area it is in.

### 2. Add items

On the **Items** tab, select **Add item**. Only a **type** and a **main colour** are needed:

- **Name** — leave it empty and one is made from the colour, pattern and type, such as "Navy striped Oxford".
- **Type** and **Subtype** — Shirt › Oxford, Trousers › Jeans. Each subtype belongs to one type.
- **Main colour** and **Accent colours** — from a fixed palette of 22 colours.
- **Pattern**, **Fit**, **Material**, **Brand**, **Size** and **Owner** — all optional. The owner is one of the people set up in Home Assistant.
- **Photo** — select **Add photo** to upload one (on a phone this can open the camera), paste a picture into the
  dialog, or type a web address and select **Fetch**. To use the maker's own product photo, fill in the item's
  details first and select **Search the web**: an image search for them, such as "Uniqlo navy striped cotton Oxford
  shirt", opens in a new tab. Copy the picture or its address there and paste it into the dialog.
- **Location** — where it is now.

### 3. Move, retire and tidy up

- **Move** an item with the location picker on its card, or by editing it.
- **Retire** an item you no longer wear: it leaves its location and its entity, but keeps its details and photo. Find
  it again by choosing **Retired** in the location filter, and bring it back by picking a location and saving.
- **Delete** only an item added by mistake: it cannot be undone.
- On the **Lists** tab, add, rename or merge types, subtypes, patterns, fits,
  materials and brands. An entry that items use cannot be
  deleted; merge it into another one instead, which changes every item that used it.

## What Gets Created

- **One device**, Wardrobe, that every entity belongs to.
- **One `select` entity per item that is not retired**, such as `select.wardrobe_navy_striped_oxford`. Its value is the
  item's location; choosing another location moves the item. Its picture is the item's photo.
- **One `sensor` per location**, such as `sensor.wardrobe_laundry`, counting the items in it.

Details of every entity, attribute and action: [Configuration Reference](CONFIGURATION.md).

## Next Steps

- [Configuration Reference](CONFIGURATION.md) — entities, attributes, actions, photos and backups
- [Examples](EXAMPLES.md) — automations and dashboard cards

## Support

If something does not work as described, please [open an issue](https://github.com/antonynaumovic/ha-wardrobe/issues)
and attach the integration's diagnostics (**Settings** → **Devices & Services** → **Wardrobe** → ⋮ → **Download
diagnostics**).
