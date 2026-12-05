// The Locations: add, edit, Move everything out of one, and delete an empty one.

import { css, html, nothing } from "lit";
import { live } from "lit/directives/live.js";

import { define } from "./define";
import { label } from "./format";
import { sharedStyles } from "./styles";
import type { Location } from "./types";
import { WardrobeView } from "./view-base";

interface LocationDraft {
  name: string;
  kind: string;
  area_id: string | null;
}

export class WardrobeLocationsView extends WardrobeView {
  static override properties = {
    ...WardrobeView.properties,
    adding: { state: true },
    editing: { state: true },
    draft: { state: true },
    moveTargets: { state: true },
  };

  protected adding = false;
  protected editing: string | null = null;
  protected draft: LocationDraft = { name: "", kind: "wardrobe", area_id: null };
  /** The Location each one's "Move everything to" picker points at. */
  protected moveTargets: Record<string, string> = {};

  private get areas(): { id: string; name: string }[] {
    return Object.values(this.hass.areas ?? {})
      .map((area) => ({ id: area.area_id, name: area.name }))
      .sort((a, b) => a.name.localeCompare(b.name));
  }

  private startAdding(): void {
    this.editing = null;
    this.adding = true;
    this.draft = { name: "", kind: "wardrobe", area_id: null };
  }

  private startEditing(location: Location): void {
    this.adding = false;
    this.editing = location.id;
    this.draft = { name: location.name, kind: location.kind, area_id: location.area_id };
  }

  private cancel(): void {
    this.adding = false;
    this.editing = null;
  }

  private async save(event: Event): Promise<void> {
    event.preventDefault();
    const { name, kind, area_id } = this.draft;
    const saved = this.editing
      ? await this.run(() => this.api.updateLocation(this.editing!, { name, kind, area_id }))
      : await this.run(() => this.api.addLocation(name, kind, area_id));
    if (saved) {
      this.cancel();
    }
  }

  private async deleteLocation(location: Location): Promise<void> {
    if (confirm(`Delete ${location.name}?`)) {
      await this.run(() => this.api.deleteLocation(location.id));
    }
  }

  private async moveAll(location: Location): Promise<void> {
    const target = this.moveTargets[location.id];
    if (target) {
      await this.run(() => this.api.moveAll(location.id, target));
    }
  }

  private renderForm() {
    const draft = this.draft;
    return html`<form class="card editor" @submit=${this.save}>
      <label class="field">
        Name
        <input
          required
          .value=${draft.name}
          @input=${(event: Event) => (this.draft = { ...draft, name: (event.target as HTMLInputElement).value })}
        />
      </label>
      <label class="field">
        Kind
        <select @change=${(event: Event) => (this.draft = { ...draft, kind: (event.target as HTMLSelectElement).value })}>
          ${this.catalogue.location_kinds.map(
            (kind) => html`<option value=${kind} .selected=${live(kind === draft.kind)}>${label(kind)}</option>`,
          )}
        </select>
      </label>
      <label class="field">
        Area
        <select
          @change=${(event: Event) =>
            (this.draft = { ...draft, area_id: (event.target as HTMLSelectElement).value || null })}
        >
          <option value="" .selected=${live(!draft.area_id)}>No area</option>
          ${this.areas.map((area) => html`<option value=${area.id} .selected=${live(area.id === draft.area_id)}>${area.name}</option>`)}
        </select>
      </label>
      <div class="row buttons">
        <button type="button" @click=${this.cancel}>Cancel</button>
        <button type="submit" class="primary" ?disabled=${!draft.name.trim()}>${this.editing ? "Save" : "Add"}</button>
      </div>
    </form>`;
  }

  private renderLocation(location: Location) {
    if (this.editing === location.id) {
      return this.renderForm();
    }
    const others = this.sortedLocations.filter((other) => other.id !== location.id);
    const area = location.area_id ? this.hass.areas?.[location.area_id]?.name : undefined;
    const target = this.moveTargets[location.id] ?? "";
    return html`<article class="card location">
      <div class="heading">
        <span class="name">${location.name}</span>
        <span class="muted">${[label(location.kind), area].filter(Boolean).join(" · ")}</span>
      </div>
      <span class="count">${location.item_count} ${location.item_count === 1 ? "item" : "items"}</span>
      <div class="row actions">
        ${location.item_count && others.length
          ? html`<select
                aria-label="Move everything in ${location.name} to"
                @change=${(event: Event) =>
                  (this.moveTargets = { ...this.moveTargets, [location.id]: (event.target as HTMLSelectElement).value })}
              >
                <option value="" .selected=${live(!target)}>Move everything to…</option>
                ${others.map((other) => html`<option value=${other.id} .selected=${live(other.id === target)}>${other.name}</option>`)}
              </select>
              <button ?disabled=${!target} @click=${() => this.moveAll(location)}>Move</button>`
          : nothing}
        <span class="spacer"></span>
        <button @click=${() => this.startEditing(location)}>Edit</button>
        <button
          class="danger"
          ?disabled=${location.item_count > 0}
          title=${location.item_count ? "Move its items elsewhere first" : ""}
          @click=${() => this.deleteLocation(location)}
        >
          Delete
        </button>
      </div>
    </article>`;
  }

  protected override render() {
    return html`
      <div class="row toolbar">
        <span class="muted">Wardrobes, drawers, shelves, the laundry — anywhere clothes can be.</span>
        <span class="spacer"></span>
        <button class="primary" @click=${this.startAdding} ?disabled=${this.adding}>Add location</button>
      </div>
      ${this.adding ? this.renderForm() : nothing}
      <div class="list">${this.sortedLocations.map((location) => this.renderLocation(location))}</div>
      ${this.catalogue.locations.length || this.adding ? nothing : html`<p class="muted empty">No locations yet.</p>`}
    `;
  }

  static override styles = [
    sharedStyles,
    css`
      :host {
        display: block;
        max-width: 900px;
      }
      .toolbar {
        margin-bottom: 16px;
      }
      .spacer {
        flex: 1;
      }
      .list {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .location {
        display: grid;
        grid-template-columns: 1fr auto;
        gap: 8px 16px;
        padding: 14px 16px;
      }
      .heading {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }
      .name {
        font-size: 1.05rem;
        font-weight: 500;
      }
      .count {
        align-self: center;
        color: var(--secondary-text-color);
      }
      .actions {
        grid-column: 1 / -1;
      }
      .editor {
        display: grid;
        grid-template-columns: 2fr 1fr 1fr;
        gap: 12px;
        padding: 16px;
        margin-bottom: 10px;
      }
      .editor .buttons {
        grid-column: 1 / -1;
        justify-content: flex-end;
      }
      .empty {
        padding: 32px 0;
        text-align: center;
      }
      @media (max-width: 640px) {
        .editor {
          grid-template-columns: 1fr;
        }
      }
    `,
  ];
}

define("wardrobe-locations-view", WardrobeLocationsView);
