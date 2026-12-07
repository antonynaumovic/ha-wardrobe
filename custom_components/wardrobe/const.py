"""Constants for wardrobe."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "wardrobe"

# Sent with the catalogue once it has loaded and after every change, so a listener outlives a reload of the entry.
SIGNAL_CATALOGUE = f"{DOMAIN}_catalogue"
