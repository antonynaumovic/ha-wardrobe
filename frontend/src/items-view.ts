// Every Item as a card, with filters, a quick Move on each card, and the dialog to add or edit one.

import { css, html, nothing } from "lit";
import { live } from "lit/directives/live.js";

import { define } from "./define";
import type { WardrobeItemDialog } from "./item-dialog";
import "./item-dialog";
import { COLOUR_SWATCHES, label } from "./format";
import { sharedStyles } from "./styles";
import type { Item } from "./types";
import { WardrobeView, byName } from "./view-base";
import "./wardrobe-photo";

const RETIRED = "__retired__";

interface Filters {
  search: string;
  location: string;
  type: string;
  colour: string;
  owner: string;
}

const NO_FILTERS: Filters = { search: "", location: "", type: "", colour: "", owner: "" };

export class WardrobeItemsView extends WardrobeView {
  static override properties = { ...WardrobeView.properties, filters: { state: true } };

  protected filters: Filters = { ...NO_FILTERS };

  private get dialog(): WardrobeItemDialog {
    return this.renderRoot.querySelector("wardrobe-item-dialog") as WardrobeItemDialog;
  }

  private filter<K extends keyof Filters>(key: K, value: string): void {
    this.filters = { ...this.filters, [key]: value };
  }

  private itemMatches(item: Item): boolean {
    const { search, location, type, colour, owner } = this.filters;
    if (location === RETIRED ? !item.retired : item.retired || (location && item.location_id !== location)) {
      return false;
    }
    if (type && item.type_id !== type) {
      return false;
    }
    if (colour && item.main_colour !== colour && !item.accent_colours.includes(colour)) {
      return false;
    }
    if (owner && item.owner !== owner) {
      return false;
    }
    if (search) {
      const haystack = [
        item.display_name,
        item.size,
        this.entryName("type", item.type_id),
        this.entryName("subtype", item.subtype_id),
        this.entryName("pattern", item.pattern_id),
        this.entryName("fit", item.fit_id),
        this.entryName("material", item.material_id),
        this.entryName("brand", item.brand_id),
        this.locationName(item.location_id),
        this.personName(item.owner),
      ]
        .filter(Boolean)
        .join(" ")
        .toLocaleLowerCase();
      return search
        .toLocaleLowerCase()
        .split(/\s+/)
        .every((word) => haystack.includes(word));
    }
    return true;
  }

  private select(key: keyof Filters, all: string, options: { id: string; name: string }[]) {
    return html`<select
      aria-label=${all}
      @change=${(event: Event) => this.filter(key, (event.target as HTMLSelectElement).value)}
    >
      <option value="" .selected=${live(!this.filters[key])}>${all}</option>
      ${options.map(
        (option) => html`<option value=${option.id} .selected=${live(this.filters[key] === option.id)}>${option.name}</option>`,
      )}
    </select>`;
  }

  private renderCard(item: Item) {
    const kind = this.entryName("subtype", item.subtype_id) ?? this.entryName("type", item.type_id);
    const details = [kind, this.entryName("brand", item.brand_id), item.size, this.personName(item.owner)].filter(Boolean).join(" · ");
    return html`<article class="card item ${item.retired ? "retired" : ""}">
      <button class="open" @click=${() => this.dialog.open(item)} aria-label="Edit ${item.display_name}">
        <wardrobe-photo .api=${this.api} .photoId=${item.photo} .colour=${item.main_colour}></wardrobe-photo>
        <div class="text">
          <span class="name">${item.display_name}</span>
          <span class="muted details">${details}</span>
          <span class="row swatches">
            ${[item.main_colour, ...item.accent_colours].map(
              (colour) =>
                html`<span class="swatch" title=${label(colour)} style="background: ${COLOUR_SWATCHES[colour]}"></span>`,
            )}
          </span>
        </div>
      </button>
      ${item.retired
        ? html`<span class="muted where">Retired</span>`
        : html`<select
            class="where"
            aria-label="Move ${item.display_name}"
            @change=${(event: Event) => this.run(() => this.api.moveItem(item.id, (event.target as HTMLSelectElement).value))}
          >
            ${this.sortedLocations.map(
              (location) =>
                html`<option value=${location.id} .selected=${live(location.id === item.location_id)}>${location.name}</option>`,
            )}
          </select>`}
    </article>`;
  }

  protected override render() {
    const lists = this.catalogue.lists;
    const items = this.catalogue.items
      .filter((item) => this.itemMatches(item))
      .sort((a, b) => a.display_name.localeCompare(b.display_name));
    const filtered = Object.values(this.filters).some(Boolean);
    const noLocations = this.catalogue.locations.length === 0;
    const retiredCount = this.catalogue.items.filter((item) => item.retired).length;
    return html`
      <div class="toolbar row">
        <input
          class="search"
          type="search"
          placeholder="Search"
          .value=${this.filters.search}
          @input=${(event: Event) => this.filter("search", (event.target as HTMLInputElement).value)}
        />
        ${this.select("location", "All locations", [
          ...this.sortedLocations,
          ...(retiredCount || this.filters.location === RETIRED ? [{ id: RETIRED, name: `Retired (${retiredCount})` }] : []),
        ])}
        ${this.select("type", "All types", byName(lists.type))}
        ${this.select(
          "colour",
          "All colours",
          this.catalogue.colours.map((colour) => ({ id: colour, name: label(colour) })),
        )}
        ${this.people.length ? this.select("owner", "Everyone's", this.people) : nothing}
        ${filtered ? html`<button @click=${() => (this.filters = { ...NO_FILTERS })}>Clear</button>` : nothing}
        <span class="spacer"></span>
        <button
          class="primary"
          ?disabled=${noLocations}
          title=${noLocations ? "Add a location first" : ""}
          @click=${() => this.dialog.open(null, this.filters.location === RETIRED ? "" : this.filters.location)}
        >
          Add item
        </button>
      </div>
      ${items.length
        ? html`<div class="grid">${items.map((item) => this.renderCard(item))}</div>`
        : html`<p class="muted empty">
            ${noLocations
              ? "Start by adding a location, such as a wardrobe or a drawer, on the Locations tab."
              : filtered
                ? "Nothing matches these filters."
                : retiredCount === this.catalogue.items.length && retiredCount
                  ? `Every item is retired. Choose "Retired" under All locations to see them.`
                  : "No clothes yet. Add your first item."}
          </p>`}
      <wardrobe-item-dialog .hass=${this.hass} .api=${this.api} .catalogue=${this.catalogue}></wardrobe-item-dialog>
    `;
  }

  static override styles = [
    sharedStyles,
    css`
      :host {
        display: block;
      }
      .toolbar {
        margin-bottom: 16px;
      }
      .search {
        flex: 1 1 200px;
        min-width: 160px;
      }
      .spacer {
        flex: 1;
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
        gap: 12px;
      }
      .item {
        display: flex;
        flex-direction: column;
        overflow: hidden;
      }
      .item.retired {
        opacity: 0.6;
      }
      button.open {
        display: flex;
        flex-direction: column;
        flex: 1;
        padding: 0;
        border: none;
        border-radius: 0;
        text-align: left;
      }
      button.open:hover {
        background: var(--secondary-background-color);
      }
      wardrobe-photo {
        width: 100%;
        aspect-ratio: 1;
      }
      .text {
        display: flex;
        flex-direction: column;
        gap: 4px;
        padding: 10px 12px 6px;
      }
      .name {
        font-weight: 500;
      }
      .details {
        font-size: 0.85rem;
      }
      .swatches {
        gap: 4px;
      }
      .where {
        margin: 0 12px 12px;
      }
      span.where {
        font-size: 0.85rem;
      }
      .empty {
        padding: 48px 16px;
        text-align: center;
      }
    `,
  ];
}

define("wardrobe-items-view", WardrobeItemsView);
