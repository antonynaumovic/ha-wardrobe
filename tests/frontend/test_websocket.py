"""Tests for the websocket commands: the catalogue subscription and every change the page can make."""

from typing import Any

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import MockHAClientWebSocket, WebSocketGenerator

from homeassistant.core import HomeAssistant

pytestmark = pytest.mark.integration


class Client:
    """A websocket client that sends one command and returns its answer."""

    def __init__(self, ws: MockHAClientWebSocket) -> None:
        """Wrap a connected client."""
        self.ws = ws
        self._id = 0

    async def send(self, command: str, **fields: Any) -> dict[str, Any]:
        """
        Send a command and wait for its answer.

        Returns:
            The answer, successful or not.

        """
        self._id += 1
        await self.ws.send_json({"id": self._id, "type": command, **fields})
        return await self.ws.receive_json()

    async def result(self, command: str, **fields: Any) -> Any:
        """
        Send a command that must succeed.

        Returns:
            Its result.

        """
        answer = await self.send(command, **fields)
        assert answer["success"], answer
        return answer["result"]


@pytest.fixture
async def client(hass: HomeAssistant, init_integration: MockConfigEntry, hass_ws_client: WebSocketGenerator) -> Client:
    """Return a client connected to the loaded catalogue."""
    return Client(await hass_ws_client(hass))


@pytest.fixture
def catalogue(init_integration: MockConfigEntry) -> Any:
    """Return the loaded catalogue, to find ids and check what a command did."""
    return init_integration.runtime_data.catalogue


def _named(records: Any, name: str) -> Any:
    return next(record for record in records if record.name == name)


async def test_subscribe_sends_the_catalogue_and_every_change(client: Client, catalogue: Any) -> None:
    """The first event is the whole catalogue; a change sends it again, and unsubscribing stops the events."""
    await client.result("wardrobe/subscribe")
    first = (await client.ws.receive_json())["event"]

    assert {(location["name"], location["item_count"]) for location in first["locations"]} == {
        ("Bedroom wardrobe", 1),
        ("Laundry", 0),
    }
    [item] = first["items"]
    assert item["display_name"] == "Navy striped Oxford"
    assert item["retired"] is False
    assert {"brand", "fit", "material", "pattern", "subtype", "type"} == set(first["lists"])
    assert "navy" in first["colours"]
    assert "laundry" in first["location_kinds"]

    laundry = catalogue.location_named("Laundry")
    catalogue.move_item(item["id"], laundry.id)
    second = (await client.ws.receive_json())["event"]
    assert second["items"][0]["location_id"] == laundry.id

    await client.result("unsubscribe_events", subscription=1)
    catalogue.move_item(item["id"], catalogue.location_named("Bedroom wardrobe").id)
    answer = await client.send("wardrobe/item/retire", item_id=item["id"])
    assert answer["id"] == 3


async def test_subscription_outlives_a_reload(
    hass: HomeAssistant, client: Client, init_integration: MockConfigEntry
) -> None:
    """A page that stays open through a reload gets the new catalogue and its changes."""
    await client.result("wardrobe/subscribe")
    await client.ws.receive_json()

    assert await hass.config_entries.async_reload(init_integration.entry_id)
    reloaded = (await client.ws.receive_json())["event"]
    assert len(reloaded["locations"]) == 2

    init_integration.runtime_data.catalogue.add_location("Suitcase", "away")
    changed = (await client.ws.receive_json())["event"]
    assert len(changed["locations"]) == 3


async def test_item_lifecycle(client: Client, catalogue: Any) -> None:
    """Add, edit, Move, Retire, bring back and delete an Item."""
    wardrobe = catalogue.location_named("Bedroom wardrobe")
    laundry = catalogue.location_named("Laundry")
    belt = _named(catalogue.list_entries("type").values(), "Belt")

    added = await client.result(
        "wardrobe/item/add", location_id=wardrobe.id, fields={"type_id": belt.id, "main_colour": "brown"}
    )
    assert added["display_name"] == "Brown Belt"

    updated = await client.result("wardrobe/item/update", item_id=added["id"], changes={"name": "Work belt"})
    assert updated["display_name"] == "Work belt"
    cleared = await client.result("wardrobe/item/update", item_id=added["id"], changes={"name": None})
    assert cleared["display_name"] == "Brown Belt"

    moved = await client.result("wardrobe/item/move", item_id=added["id"], location_id=laundry.id)
    assert moved["location_id"] == laundry.id

    retired = await client.result("wardrobe/item/retire", item_id=added["id"])
    assert retired["retired"] is True
    assert retired["location_id"] is None

    back = await client.result("wardrobe/item/unretire", item_id=added["id"], location_id=wardrobe.id)
    assert back["location_id"] == wardrobe.id

    assert await client.result("wardrobe/item/delete", item_id=added["id"]) is None
    assert added["id"] not in catalogue.items


async def test_location_lifecycle(client: Client, catalogue: Any) -> None:
    """Add, edit and delete a Location."""
    added = await client.result("wardrobe/location/add", name="Hallway hooks", kind="other")
    assert added["area_id"] is None

    updated = await client.result(
        "wardrobe/location/update", location_id=added["id"], changes={"name": "Hall hooks", "kind": "away"}
    )
    assert (updated["name"], updated["kind"]) == ("Hall hooks", "away")

    assert await client.result("wardrobe/location/delete", location_id=added["id"]) is None
    assert added["id"] not in catalogue.locations


async def test_move_everything_to_another_location(client: Client, catalogue: Any) -> None:
    """Everything in one Location goes to the other, and the answer says how much that was."""
    wardrobe = catalogue.location_named("Bedroom wardrobe")
    laundry = catalogue.location_named("Laundry")

    result = await client.result("wardrobe/location/move_all", from_location_id=wardrobe.id, to_location_id=laundry.id)

    assert result == {"moved": 1}
    assert len(catalogue.items_at(laundry.id)) == 1


async def test_list_lifecycle(client: Client, catalogue: Any) -> None:
    """Add a Pattern, rename it, Merge an in-use one into it; add and delete a Subtype."""
    striped = _named(catalogue.list_entries("pattern").values(), "Striped")

    added = await client.result("wardrobe/list/add", list="pattern", name="Pinstripe")
    renamed = await client.result("wardrobe/list/rename", list="pattern", entry_id=added["id"], name="Pin stripe")
    assert renamed["name"] == "Pin stripe"

    merged = await client.result("wardrobe/list/merge", list="pattern", source_id=striped.id, target_id=added["id"])
    assert merged == {"changed": 1}
    assert striped.id not in catalogue.list_entries("pattern")

    shirt = _named(catalogue.list_entries("type").values(), "Shirt")
    subtype = await client.result("wardrobe/list/add", list="subtype", name="Grandad collar", parent_id=shirt.id)
    assert subtype["parent_id"] == shirt.id
    assert await client.result("wardrobe/list/delete", list="subtype", entry_id=subtype["id"]) is None


@pytest.mark.parametrize(
    ("command", "fields", "code", "placeholders"),
    [
        ("wardrobe/item/move", {"item_id": "nope", "location_id": "nope"}, "not_found", {"kind": "item"}),
        ("wardrobe/location/add", {"name": "Laundry", "kind": "laundry"}, "name_taken", {"name": "Laundry"}),
        ("wardrobe/location/add", {"name": "Attic", "kind": "attic"}, "invalid_value", {"field": "kind"}),
    ],
    ids=["unknown_item", "name_taken", "bad_kind"],
)
async def test_refusal_is_a_translated_error(
    client: Client, command: str, fields: dict[str, Any], code: str, placeholders: dict[str, str]
) -> None:
    """A change the catalogue refuses answers with the refusal's code, translation key and placeholders."""
    answer = await client.send(command, **fields)

    assert answer["success"] is False
    error = answer["error"]
    assert error["code"] == code
    assert error["translation_domain"] == "wardrobe"
    assert placeholders.items() <= error["translation_placeholders"].items()


async def test_deleting_a_location_in_use_is_refused(client: Client, catalogue: Any) -> None:
    """A Location that holds Items cannot be deleted."""
    answer = await client.send("wardrobe/location/delete", location_id=catalogue.location_named("Bedroom wardrobe").id)

    assert answer["error"]["code"] == "in_use"
    assert answer["error"]["translation_placeholders"]["count"] == "1"


@pytest.mark.parametrize(
    ("command", "fields"),
    [
        ("wardrobe/item/update", {"item_id": "x", "changes": {"location_id": "y"}}),
        ("wardrobe/list/add", {"list": "season", "name": "Winter"}),
        ("wardrobe/item/move", {"item_id": "x"}),
    ],
    ids=["field_an_item_does_not_have", "unknown_list", "missing_field"],
)
async def test_malformed_command_is_refused(client: Client, command: str, fields: dict[str, Any]) -> None:
    """The schema keeps out what the catalogue would never accept."""
    answer = await client.send(command, **fields)

    assert answer["error"]["code"] == "invalid_format"


@pytest.mark.parametrize("command", ["wardrobe/subscribe", "wardrobe/location/add"])
async def test_command_without_a_loaded_entry(
    hass: HomeAssistant, init_integration: MockConfigEntry, client: Client, command: str
) -> None:
    """Once Wardrobe is unloaded every command answers that it is not loaded."""
    await hass.config_entries.async_unload(init_integration.entry_id)

    answer = await client.send(command, **({"name": "Attic", "kind": "other"} if "location" in command else {}))

    assert answer["error"]["code"] == "not_found"
    assert answer["error"]["translation_key"] == "not_loaded"
