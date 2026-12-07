// Every call the panel makes to the integration: websocket commands and the Photo views.

import type { Catalogue, HomeAssistant, Item, ItemFields, ListEntry, ListKind, Location, WardrobeError } from "./types";

const PHOTOS_URL = "/api/wardrobe/photos";
// A signed Photo address lasts a day; the panel re-signs well before then.
const SIGNATURE_SECONDS = 24 * 60 * 60;
const RESIGN_AFTER_MS = 12 * 60 * 60 * 1000;

export class WardrobeApi {
  private signed = new Map<string, { path: string; at: number }>();
  private watchingConnection = false;

  constructor(private readonly hass: () => HomeAssistant) {}

  subscribe(callback: (catalogue: Catalogue) => void): Promise<() => Promise<void>> {
    return this.hass().connection.subscribeMessage<Catalogue>(callback, { type: "wardrobe/subscribe" });
  }

  private call<T>(type: string, fields: Record<string, unknown>): Promise<T> {
    return this.hass().callWS<T>({ type: `wardrobe/${type}`, ...fields });
  }

  addItem(location_id: string, fields: ItemFields): Promise<Item> {
    return this.call("item/add", { location_id, fields });
  }

  updateItem(item_id: string, changes: ItemFields): Promise<Item> {
    return this.call("item/update", { item_id, changes });
  }

  moveItem(item_id: string, location_id: string): Promise<Item> {
    return this.call("item/move", { item_id, location_id });
  }

  retireItem(item_id: string): Promise<Item> {
    return this.call("item/retire", { item_id });
  }

  unretireItem(item_id: string, location_id: string): Promise<Item> {
    return this.call("item/unretire", { item_id, location_id });
  }

  deleteItem(item_id: string): Promise<null> {
    return this.call("item/delete", { item_id });
  }

  addLocation(name: string, kind: string, area_id: string | null): Promise<Location> {
    return this.call("location/add", { name, kind, area_id });
  }

  updateLocation(location_id: string, changes: Partial<Pick<Location, "name" | "kind" | "area_id">>): Promise<Location> {
    return this.call("location/update", { location_id, changes });
  }

  deleteLocation(location_id: string): Promise<null> {
    return this.call("location/delete", { location_id });
  }

  moveAll(from_location_id: string, to_location_id: string): Promise<{ moved: number }> {
    return this.call("location/move_all", { from_location_id, to_location_id });
  }

  addListEntry(list: ListKind, name: string, parent_id: string | null = null): Promise<ListEntry> {
    return this.call("list/add", { list, name, parent_id });
  }

  renameListEntry(list: ListKind, entry_id: string, name: string): Promise<ListEntry> {
    return this.call("list/rename", { list, entry_id, name });
  }

  deleteListEntry(list: ListKind, entry_id: string): Promise<null> {
    return this.call("list/delete", { list, entry_id });
  }

  mergeListEntry(list: ListKind, source_id: string, target_id: string): Promise<{ changed: number }> {
    return this.call("list/merge", { list, source_id, target_id });
  }

  /** Upload a picture file and return the new Photo's id. */
  uploadPhoto(file: Blob): Promise<string> {
    const form = new FormData();
    form.append("file", file);
    return this.photoRequest({ method: "POST", body: form });
  }

  /** Have Home Assistant download a picture from a web address and return the new Photo's id. */
  downloadPhoto(url: string): Promise<string> {
    return this.photoRequest({
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
  }

  private async photoRequest(init: RequestInit): Promise<string> {
    const response = await this.hass().fetchWithAuth(PHOTOS_URL, init);
    const body = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = `Home Assistant could not take the photo (error ${response.status}).`;
      const error: WardrobeError = { message, ...body, translation_domain: body.translation_key ? "wardrobe" : undefined };
      throw error;
    }
    return body.photo_id as string;
  }

  /** Return an address an `<img>` can load a Photo from: signed, because an `<img>` cannot send the login. */
  async photoUrl(photoId: string, thumbnail: boolean): Promise<string> {
    if (!this.watchingConnection) {
      // A lost connection may be a restart, after which Home Assistant counts every old signature as a failed login.
      this.hass().connection.addEventListener("disconnected", () => this.signed.clear());
      this.watchingConnection = true;
    }
    const path = `${PHOTOS_URL}/${photoId}${thumbnail ? "?size=thumb" : ""}`;
    const cached = this.signed.get(path);
    if (cached && Date.now() - cached.at < RESIGN_AFTER_MS) {
      return cached.path;
    }
    const result = await this.hass().callWS<{ path: string }>({
      type: "auth/sign_path",
      path,
      expires: SIGNATURE_SECONDS,
    });
    this.signed.set(path, { path: result.path, at: Date.now() });
    return result.path;
  }
}
