"""
The HTTP views for Photos: add one by upload or from a web address, and serve one to a logged-in user.

Both views require authentication. An `<img>` cannot send the auth header, so a page that shows a Photo uses a signed
path (`auth/sign_path` over the websocket, or `async_sign_path` for an entity picture), which the auth middleware
accepts in its place.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from aiohttp import web

from custom_components.wardrobe.catalogue import WardrobeCatalogueError
from custom_components.wardrobe.catalogue.photos import MAX_UPLOAD_BYTES, WardrobePhotos
from custom_components.wardrobe.const import DOMAIN
from homeassistant.components.http import KEY_HASS, HomeAssistantView

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

PHOTOS_URL = "/api/wardrobe/photos"
CACHE_HEADERS = {"Cache-Control": "private, max-age=31536000, immutable"}


def _photos(hass: HomeAssistant) -> WardrobePhotos | None:
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        return entry.runtime_data.photos
    return None


def photo_path(photo_id: str, *, thumbnail: bool = False) -> str:
    """
    Return the URL path a Photo is served at.

    Returns:
        The path, without a signature.

    """
    return f"{PHOTOS_URL}/{photo_id}?size=thumb" if thumbnail else f"{PHOTOS_URL}/{photo_id}"


class WardrobePhotoUploadView(HomeAssistantView):
    """Add a Photo from a multipart `file` upload, or from JSON `{"url": ...}`."""

    url = PHOTOS_URL
    name = "api:wardrobe:photos"

    async def post(self, request: web.Request) -> web.Response:
        """
        Store the picture and return the new Photo's id.

        Returns:
            `{"photo_id": ...}`, or an error with its translation key.

        """
        hass = request.app[KEY_HASS]
        if (photos := _photos(hass)) is None:
            return self.json_message("Wardrobe is not loaded", HTTPStatus.SERVICE_UNAVAILABLE)

        request._client_max_size = MAX_UPLOAD_BYTES + 1024 * 1024  # noqa: SLF001 - Core's image_upload does the same.
        try:
            if request.content_type == "application/json":
                body = await request.json()
                url = body.get("url") if isinstance(body, dict) else None
                if not isinstance(url, str):
                    return self.json_message("Expected a url", HTTPStatus.BAD_REQUEST)
                photo_id = await photos.async_download(url)
            else:
                form = await request.post()
                upload = form.get("file")
                if not isinstance(upload, web.FileField):
                    return self.json_message("Expected a file", HTTPStatus.BAD_REQUEST)
                data = await hass.async_add_executor_job(upload.file.read)
                photo_id = await photos.async_add(data)
        except WardrobeCatalogueError as error:
            return self.json(
                {"message": str(error), "translation_key": error.translation_key, "placeholders": error.placeholders},
                HTTPStatus.BAD_REQUEST,
            )
        except web.HTTPRequestEntityTooLarge:
            return self.json_message("The photo is too large", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        return self.json({"photo_id": photo_id})


class WardrobePhotoView(HomeAssistantView):
    """Serve a Photo; `?size=thumb` serves the thumbnail."""

    url = PHOTOS_URL + "/{photo_id}"
    name = "api:wardrobe:photo"

    async def get(self, request: web.Request, photo_id: str) -> web.StreamResponse:
        """
        Send the Photo's file.

        Returns:
            The JPEG, or 404 when there is no such Photo.

        """
        hass = request.app[KEY_HASS]
        if (photos := _photos(hass)) is None:
            return web.Response(status=HTTPStatus.SERVICE_UNAVAILABLE)
        path = photos.path(photo_id, thumbnail=request.query.get("size") == "thumb")
        if path is None or not await hass.async_add_executor_job(path.is_file):
            return web.Response(status=HTTPStatus.NOT_FOUND)
        return web.FileResponse(path, headers=CACHE_HEADERS)
