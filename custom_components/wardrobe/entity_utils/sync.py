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

    A removed entity leaves the entity registry too, so a record that comes back — an Item brought back from Retired —
    gets its entity again under the same unique ID.
    """
    known: set[str] = set()
    hass = coordinator.hass

    @callback
    def _sync() -> None:
        wanted = set(record_ids())
        if new := wanted - known:
            async_add_entities([create(record_id) for record_id in sorted(new)])
            known.update(new)
        if gone := known - wanted:
            registry = er.async_get(hass)
            for record_id in gone:
                if entity_id := registry.async_get_entity_id(platform_domain, DOMAIN, record_id):
                    registry.async_remove(entity_id)
            known.difference_update(gone)

    _sync()
    coordinator.config_entry.async_on_unload(coordinator.async_add_listener(_sync))
