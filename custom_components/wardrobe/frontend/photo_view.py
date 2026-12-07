"""
The HTTP views for Photos: add one by upload or from a web address, and serve one to a logged-in user.

Both views require authentication. An `<img>` cannot send the auth header, so a page that shows a Photo uses a signed
path (`auth/sign_path` over the websocket, or `async_sign_path` for an entity picture), which the auth middleware
accepts in its place.
"""

from http import HTTPStatus

from aiohttp import web

from custom_components.wardrobe.catalogue import WardrobeCatalogueError
from custom_components.wardrobe.catalogue.photos import MAX_UPLOAD_BYTES
from custom_components.wardrobe.data import loaded_data
from homeassistant.components.http import KEY_HASS, HomeAssistantView

PHOTOS_URL = "/api/wardrobe/photos"
CACHE_HEADERS = {"Cache-Control": "private, max-age=31536000, immutable"}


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
        if (data := loaded_data(hass)) is None:
            return self.json_message("Wardrobe is not loaded", HTTPStatus.SERVICE_UNAVAILABLE)

        request._client_max_size = MAX_UPLOAD_BYTES + 1024 * 1024  # noqa: SLF001 - Core's image_upload does the same.
        try:
            if request.content_type == "application/json":
                try:
                    body = await request.json()
                except ValueError:
                    return self.json_message("Expected JSON", HTTPStatus.BAD_REQUEST)
                url = body.get("url") if isinstance(body, dict) else None
                if not isinstance(url, str):
                    return self.json_message("Expected a url", HTTPStatus.BAD_REQUEST)
                photo_id = await data.photos.async_download(url)
            else:
                form = await request.post()
                upload = form.get("file")
                if not isinstance(upload, web.FileField):
                    return self.json_message("Expected a file", HTTPStatus.BAD_REQUEST)
                picture = await hass.async_add_executor_job(upload.file.read)
                photo_id = await data.photos.async_add(picture)
        except WardrobeCatalogueError as error:
            return self.json(
                {"message": str(error), "translation_key": error.translation_key, "placeholders": error.placeholders},
                HTTPStatus.BAD_REQUEST,
            )
        except web.HTTPRequestEntityTooLarge:
            return self.json_message("The photo is too large", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        # A reload during the upload replaced the catalogue, and writing through the old one would undo what came since.
        if (data := loaded_data(hass)) is None:
            return self.json_message("Wardrobe is not loaded", HTTPStatus.SERVICE_UNAVAILABLE)
        data.catalogue.add_photo(photo_id)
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
        if (data := loaded_data(hass)) is None:
            return web.Response(status=HTTPStatus.SERVICE_UNAVAILABLE)
        path = data.photos.path(photo_id, thumbnail=request.query.get("size") == "thumb")
        if path is None or not await hass.async_add_executor_job(path.is_file):
            return web.Response(status=HTTPStatus.NOT_FOUND)
        return web.FileResponse(path, headers=CACHE_HEADERS)
