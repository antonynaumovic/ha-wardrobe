# Examples

Ways to use the wardrobe outside its own page. Replace the location and entity names with your own.

## Automations

### Remind me when the laundry basket is full

```yaml
alias: Laundry reminder
triggers:
  - trigger: numeric_state
    entity_id: sensor.wardrobe_laundry
    above: 14
actions:
  - action: notify.notify
    data:
      message: "{{ states('sensor.wardrobe_laundry') }} items are waiting in the laundry."
```

### Put everything away after washing day

A button on a dashboard, or a script, that empties the laundry into the wardrobe:

```yaml
alias: Laundry put away
sequence:
  - action: wardrobe.move_all
    data:
      from_location: Laundry
      to_location: Bedroom wardrobe
    response_variable: result
  - action: notify.notify
    data:
      message: "Put away {{ result.moved }} items."
```

### Pack for a trip

Move a few chosen items to an "away" location in one go:

```yaml
action: wardrobe.move_item
target:
  entity_id:
    - select.wardrobe_navy_striped_oxford
    - select.wardrobe_black_jeans
    - select.wardrobe_brown_boots
data:
  location: Suitcase
```

## Templates

### Everything in one location

```jinja
{{ integration_entities('wardrobe')
   | select('match', 'select\.')
   | select('is_state', 'Laundry')
   | map('state_attr', 'friendly_name') | list }}
```

### Everything one person owns

```jinja
{{ integration_entities('wardrobe')
   | select('match', 'select\.')
   | select('is_state_attr', 'owner', 'person.alex')
   | map('state_attr', 'friendly_name') | list }}
```

## Dashboard Cards

### How full is each location

```yaml
type: entities
title: Wardrobe
entities:
  - sensor.wardrobe_bedroom_wardrobe
  - sensor.wardrobe_chest_of_drawers
  - sensor.wardrobe_laundry
```

### One item, with its photo and a location picker

```yaml
type: tile
entity: select.wardrobe_navy_striped_oxford
show_entity_picture: true
features:
  - type: select-options
```

## Related Documentation

- [Getting Started](GETTING_STARTED.md)
- [Configuration Reference](CONFIGURATION.md)
