"""Keep a platform's entities in step with the catalogue as records come and go."""

from collections.abc import Callable, Iterable

from custom_components.wardrobe.const import DOMAIN
from custom_components.wardrobe.coordinator import WardrobeDataUpdateCoordinator
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


@callback
def async_keep_entities_in_step(
    coordinator: WardrobeDataUpdateCoordinator,
    platform_domain: str,
    record_ids: Callable[[], Iterable[str]],
    create: Callable[[str], Entity],
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """
    Add an entity for every record that has none, and remove the entities of records that are gone.

    The first pass also removes what the registry still lists from an earlier run, for a record that has gone since.

    A removed entity leaves the entity registry too, so a record that comes back — an Item brought back from Retired —
    gets its entity again under the same unique ID.
    """
    known: set[str] = set()
    registry = er.async_get(coordinator.hass)

    @callback
    def _sync() -> None:
        wanted = set(record_ids())
        if new := wanted - known:
            async_add_entities([create(record_id) for record_id in sorted(new)])
            known.update(new)
        if gone := known - wanted:
            for record_id in gone:
                if entity_id := registry.async_get_entity_id(platform_domain, DOMAIN, record_id):
                    registry.async_remove(entity_id)
            known.difference_update(gone)

    records = set(record_ids())
    for entity in er.async_entries_for_config_entry(registry, coordinator.config_entry.entry_id):
        if entity.domain == platform_domain and entity.unique_id not in records:
            registry.async_remove(entity.entity_id)

    _sync()
    coordinator.config_entry.async_on_unload(coordinator.async_add_listener(_sync))
