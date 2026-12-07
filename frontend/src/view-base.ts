// What every view shares: the hass object, the API, the latest catalogue, and reporting a refused change.

import { LitElement } from "lit";

import type { WardrobeApi } from "./api";
import { errorText } from "./format";
import type { Catalogue, HomeAssistant, ListKind } from "./types";

/** Fired with the text to show when a change was refused; the panel shows it as a toast. */
export const ERROR_EVENT = "wardrobe-error";

export class WardrobeView extends LitElement {
  static override properties = {
    hass: { attribute: false },
    api: { attribute: false },
    catalogue: { attribute: false },
    narrow: { type: Boolean },
  };

  hass!: HomeAssistant;
  api!: WardrobeApi;
  catalogue!: Catalogue;
  narrow = false;

  /** Run a change; when it is refused, report why and return undefined. */
  protected async run<T>(
    change: () => Promise<T>,
    report = (text: string): void => this.showError(text),
  ): Promise<T | undefined> {
    try {
      return await change();
    } catch (error) {
      report(errorText(this.hass, error));
      // Puts a control the user changed back to what the catalogue says.
      this.requestUpdate();
      return undefined;
    }
  }

  protected showError(text: string): void {
    this.dispatchEvent(new CustomEvent(ERROR_EVENT, { detail: text, bubbles: true, composed: true }));
  }

  protected entryName(kind: ListKind, id: string | null): string | undefined {
    return id ? this.catalogue.lists[kind].find((entry) => entry.id === id)?.name : undefined;
  }

  protected locationName(id: string | null): string | undefined {
    return id ? this.catalogue.locations.find((location) => location.id === id)?.name : undefined;
  }

  protected get sortedLocations() {
    return [...this.catalogue.locations].sort((a, b) => a.name.localeCompare(b.name));
  }

  /** The people set up in Home Assistant, who can own an Item. */
  protected get people(): { id: string; name: string }[] {
    return Object.values(this.hass.states)
      .filter((entity) => entity.entity_id.startsWith("person."))
      .map((entity) => ({
        id: entity.entity_id,
        name: String(entity.attributes.friendly_name ?? entity.entity_id),
      }))
      .sort((a, b) => a.name.localeCompare(b.name));
  }

  protected personName(id: string | null): string | undefined {
    if (!id) {
      return undefined;
    }
    const entity = this.hass.states[id];
    return entity ? String(entity.attributes.friendly_name ?? id) : id;
  }
}

export function byName<T extends { name: string }>(entries: readonly T[]): T[] {
  return [...entries].sort((a, b) => a.name.localeCompare(b.name));
}
