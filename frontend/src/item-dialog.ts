// Add or edit one Item: every field, its Photo, its Location, and Retire, bring back or delete.

import { css, html, nothing } from "lit";
import { live } from "lit/directives/live.js";

import { define } from "./define";
import { COLOUR_SWATCHES, formatDate, label } from "./format";
import { sharedStyles } from "./styles";
import type { Item, ItemFields } from "./types";
import { WardrobeView, byName } from "./view-base";
import "./wardrobe-photo";

type Draft = Required<ItemFields> & { location_id: string };

// Google Images: the image search most likely to find a brand's own product photos.
const IMAGE_SEARCH_URL = "https://www.google.com/search?udm=2";

const EMPTY: Draft = {
  name: null,
  type_id: "",
  subtype_id: null,
  owner: null,
  main_colour: "",
  accent_colours: [],
  pattern_id: null,
  fit_id: null,
  material_id: null,
  brand_id: null,
  size: null,
  photo: null,
  location_id: "",
};

const FIELDS: (keyof ItemFields)[] = [
  "name",
  "type_id",
  "subtype_id",
  "owner",
  "main_colour",
  "accent_colours",
  "pattern_id",
  "fit_id",
  "material_id",
  "brand_id",
  "size",
  "photo",
];

export class WardrobeItemDialog extends WardrobeView {
  static override properties = {
    ...WardrobeView.properties,
    item: { state: true },
    draft: { state: true },
    busy: { state: true },
    photoBusy: { state: true },
    photoUrl: { state: true },
    error: { state: true },
  };

  /** The Item being edited, or null while adding one. */
  protected item: Item | null = null;
  protected draft: Draft = { ...EMPTY };
  protected busy = false;
  protected photoBusy = false;
  protected photoUrl = "";
  protected error?: string;
  /** Counts openings, so a Photo that arrives after the dialog moved on is not put on another Item. */
  private session = 0;

  private get dialog(): HTMLDialogElement | null {
    return this.renderRoot.querySelector("dialog");
  }

  /** Open the dialog on an Item, or on a new one in the given Location. */
  async open(item: Item | null, locationId = ""): Promise<void> {
    this.session += 1;
    this.photoBusy = false;
    this.busy = false;
    this.error = undefined;
    this.item = item;
    this.draft = item
      ? { ...EMPTY, ...Object.fromEntries(FIELDS.map((field) => [field, item[field]])), location_id: item.location_id ?? "" }
      : { ...EMPTY, location_id: locationId || this.defaultLocationId };
    this.photoUrl = "";
    await this.updateComplete;
    this.dialog?.showModal();
  }

  /** An open modal dialog covers the panel's toast, so it shows its own errors, but not those of an earlier opening. */
  protected override run<T>(change: () => Promise<T>): Promise<T | undefined> {
    const session = this.session;
    this.error = undefined;
    return super.run(change, (text) => {
      if (session === this.session && this.dialog?.open) {
        this.error = text;
      } else {
        this.showError(text);
      }
    });
  }

  /** Run the change that finishes the dialog, then close it, unless it has been opened on something else since. */
  private async finish(change: () => Promise<unknown>): Promise<void> {
    const session = this.session;
    this.busy = true;
    const done = await this.run(async () => {
      await change();
      return true;
    });
    if (session !== this.session) {
      return;
    }
    this.busy = false;
    if (done) {
      this.close();
    }
  }

  /** Where a new Item goes unless the user picks otherwise: a wardrobe, drawer or shelf before the laundry. */
  private get defaultLocationId(): string {
    const storage = ["wardrobe", "drawer", "shelf"];
    const locations = this.sortedLocations;
    return (locations.find((location) => storage.includes(location.kind)) ?? locations[0])?.id ?? "";
  }

  private close(): void {
    this.dialog?.close();
  }

  private set<K extends keyof Draft>(field: K, value: Draft[K]): void {
    this.draft = { ...this.draft, [field]: value };
  }

  private setType(typeId: string): void {
    const subtype = this.catalogue.lists.subtype.find((entry) => entry.id === this.draft.subtype_id);
    this.draft = {
      ...this.draft,
      type_id: typeId,
      subtype_id: subtype?.parent_id === typeId ? this.draft.subtype_id : null,
    };
  }

  private toggleAccent(colour: string): void {
    const accents = this.draft.accent_colours;
    this.set("accent_colours", accents.includes(colour) ? accents.filter((c) => c !== colour) : [...accents, colour]);
  }

  private async addPhoto(add: () => Promise<string>): Promise<void> {
    const session = this.session;
    this.photoBusy = true;
    const photoId = await this.run(add);
    if (session !== this.session) {
      return;
    }
    this.photoBusy = false;
    if (photoId) {
      this.set("photo", photoId);
      this.photoUrl = "";
    }
  }

  private onFile(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = "";
    if (file) {
      void this.addPhoto(() => this.api.uploadPhoto(file));
    }
  }

  private onPaste(event: ClipboardEvent): void {
    const file = [...(event.clipboardData?.files ?? [])].find((candidate) => candidate.type.startsWith("image/"));
    if (file) {
      event.preventDefault();
      void this.addPhoto(() => this.api.uploadPhoto(file));
      return;
    }
    const text = event.clipboardData?.getData("text/plain").trim() ?? "";
    const target = event.composedPath()[0];
    if (/^https?:\/\/\S+$/.test(text) && !(target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement)) {
      event.preventDefault();
      void this.addPhoto(() => this.api.downloadPhoto(text));
    }
  }

  private get changes(): ItemFields {
    const changes: Record<string, unknown> = {};
    for (const field of FIELDS) {
      const before = this.item ? this.item[field] : undefined;
      const after = this.draft[field];
      if (JSON.stringify(before) !== JSON.stringify(after)) {
        changes[field] = after;
      }
    }
    return changes as ItemFields;
  }

  private async save(event: Event): Promise<void> {
    event.preventDefault();
    const draft = { ...this.draft, name: this.draft.name?.trim() || null, size: this.draft.size?.trim() || null };
    this.draft = draft;
    const item = this.item;
    const changes = this.changes;
    await this.finish(async () => {
      if (!item) {
        const { location_id, ...fields } = draft;
        await this.api.addItem(location_id, fields);
        return;
      }
      if (Object.keys(changes).length) {
        await this.api.updateItem(item.id, changes);
      }
      if (item.retired) {
        if (draft.location_id) {
          await this.api.unretireItem(item.id, draft.location_id);
        }
      } else if (draft.location_id !== item.location_id) {
        await this.api.moveItem(item.id, draft.location_id);
      }
    });
  }

  private async retire(): Promise<void> {
    const item = this.item;
    if (item) {
      await this.finish(() => this.api.retireItem(item.id));
    }
  }

  private async deleteItem(): Promise<void> {
    const item = this.item;
    if (!item || !confirm(`Delete ${item.display_name} for good? Retire it instead to keep its details.`)) {
      return;
    }
    await this.finish(() => this.api.deleteItem(item.id));
  }

  private colourButton(colour: string, selected: boolean, onClick: () => void) {
    return html`<button
      type="button"
      class="colour ${selected ? "selected" : ""}"
      title=${label(colour)}
      aria-label=${label(colour)}
      aria-pressed=${selected}
      style="--swatch: ${COLOUR_SWATCHES[colour]}"
      @click=${onClick}
    ></button>`;
  }

  private optionalSelect(
    value: string | null,
    entries: { id: string; name: string }[],
    onChange: (value: string | null) => void,
    noneLabel = "—",
  ) {
    return html`<select @change=${(event: Event) => onChange((event.target as HTMLSelectElement).value || null)}>
      <option value="" .selected=${live(!value)}>${noneLabel}</option>
      ${entries.map((entry) => html`<option value=${entry.id} .selected=${live(entry.id === value)}>${entry.name}</option>`)}
    </select>`;
  }

  /** What to search for to find this Item's product photo, such as "Uniqlo navy striped cotton Oxford shirt". */
  private get searchQuery(): string {
    const draft = this.draft;
    const lower = (text: string | undefined) => text?.toLocaleLowerCase();
    const type = this.entryName("type", draft.type_id);
    const subtype = this.entryName("subtype", draft.subtype_id);
    return [
      this.entryName("brand", draft.brand_id),
      draft.main_colour ? label(draft.main_colour).toLocaleLowerCase() : undefined,
      lower(this.entryName("pattern", draft.pattern_id)),
      lower(this.entryName("material", draft.material_id)),
      subtype,
      subtype ? lower(type) : type,
    ]
      .filter(Boolean)
      .join(" ");
  }

  private searchTheWeb(): void {
    const url = new URL(IMAGE_SEARCH_URL);
    url.searchParams.set("q", this.searchQuery);
    window.open(url, "_blank", "noopener,noreferrer");
  }

  private renderPhoto() {
    const draft = this.draft;
    return html`<section class="photo">
      <wardrobe-photo full .api=${this.api} .photoId=${draft.photo} .colour=${draft.main_colour || "grey"}></wardrobe-photo>
      <div class="photo-actions">
        <label class="upload">
          <input type="file" accept="image/*" @change=${this.onFile} ?disabled=${this.photoBusy} />
          <span>${draft.photo ? "Replace photo" : "Add photo"}</span>
        </label>
        <div class="row url">
          <input
            type="url"
            placeholder="…or a web address"
            .value=${this.photoUrl}
            @input=${(event: Event) => (this.photoUrl = (event.target as HTMLInputElement).value)}
          />
          <button
            type="button"
            ?disabled=${!this.photoUrl || this.photoBusy}
            @click=${() => this.addPhoto(() => this.api.downloadPhoto(this.photoUrl))}
          >
            Fetch
          </button>
        </div>
        <button
          type="button"
          ?disabled=${!draft.type_id}
          title=${draft.type_id ? `Search for “${this.searchQuery}”` : "Choose a type first"}
          @click=${this.searchTheWeb}
        >
          Search the web
        </button>
        <span class="muted hint"
          >${this.photoBusy ? "Adding photo…" : "You can also paste a picture, or its web address, here."}</span
        >
        ${draft.photo
          ? html`<button type="button" class="link" @click=${() => this.set("photo", null)}>Remove photo</button>`
          : nothing}
      </div>
    </section>`;
  }

  protected override render() {
    const draft = this.draft;
    const item = this.item;
    const lists = this.catalogue?.lists;
    if (!lists) {
      return html`<dialog></dialog>`;
    }
    const subtypes = byName(lists.subtype.filter((entry) => entry.parent_id === draft.type_id));
    const valid = Boolean(draft.type_id && draft.main_colour && (item?.retired || draft.location_id));
    return html`<dialog @paste=${this.onPaste} @close=${() => (this.item = null)}>
      <form @submit=${this.save}>
        <header>
          <h2>${item ? item.display_name : "Add item"}</h2>
          ${item
            ? html`<span class="muted">
                ${item.retired ? "Retired" : `Moved ${formatDate(item.last_moved, navigator.language)}`}
              </span>`
            : nothing}
        </header>
        <div class="body">
          ${this.renderPhoto()}
          <div class="fields">
            <label class="field">
              Name
              <input
                .value=${draft.name ?? ""}
                placeholder=${item && !item.name ? item.display_name : "Leave empty to name it from its colour and type"}
                @input=${(event: Event) => this.set("name", (event.target as HTMLInputElement).value)}
              />
            </label>
            <div class="pair">
              <label class="field">
                Type
                <select required @change=${(event: Event) => this.setType((event.target as HTMLSelectElement).value)}>
                  <option value="" .selected=${live(!draft.type_id)} disabled>Choose…</option>
                  ${byName(lists.type).map(
                    (entry) => html`<option value=${entry.id} .selected=${live(entry.id === draft.type_id)}>${entry.name}</option>`,
                  )}
                </select>
              </label>
              <label class="field">
                Subtype
                ${this.optionalSelect(draft.subtype_id, subtypes, (value) => this.set("subtype_id", value))}
              </label>
            </div>
            <div class="field">
              Main colour
              <div class="colours">
                ${this.catalogue.colours.map((colour) =>
                  this.colourButton(colour, draft.main_colour === colour, () => this.set("main_colour", colour)),
                )}
              </div>
            </div>
            <div class="field">
              Accent colours
              <div class="colours">
                ${this.catalogue.colours.map((colour) =>
                  this.colourButton(colour, draft.accent_colours.includes(colour), () => this.toggleAccent(colour)),
                )}
              </div>
            </div>
            <div class="pair">
              <label class="field">
                Pattern
                ${this.optionalSelect(draft.pattern_id, byName(lists.pattern), (value) => this.set("pattern_id", value), "Plain")}
              </label>
              <label class="field">
                Fit ${this.optionalSelect(draft.fit_id, byName(lists.fit), (value) => this.set("fit_id", value))}
              </label>
            </div>
            <div class="pair">
              <label class="field">
                Material
                ${this.optionalSelect(draft.material_id, byName(lists.material), (value) => this.set("material_id", value))}
              </label>
              <label class="field">
                Brand
                ${this.optionalSelect(draft.brand_id, byName(lists.brand), (value) => this.set("brand_id", value))}
              </label>
            </div>
            <div class="pair">
              <label class="field">
                Size
                <input
                  .value=${draft.size ?? ""}
                  @input=${(event: Event) => this.set("size", (event.target as HTMLInputElement).value)}
                />
              </label>
              <label class="field">
                Owner
                ${this.optionalSelect(draft.owner, this.people, (value) => this.set("owner", value), "Anyone")}
              </label>
            </div>
            <label class="field">
              ${item?.retired ? "Bring back to" : "Location"}
              ${this.optionalSelect(
                draft.location_id || null,
                this.sortedLocations,
                (value) => this.set("location_id", value ?? ""),
                item?.retired ? "Keep retired" : "Choose…",
              )}
            </label>
          </div>
        </div>
        ${this.error ? html`<p class="error refusal" role="alert">${this.error}</p>` : nothing}
        <footer>
          ${item && !item.retired
            ? html`<button type="button" @click=${this.retire} ?disabled=${this.busy}>Retire</button>`
            : nothing}
          ${item
            ? html`<button type="button" class="danger" @click=${this.deleteItem} ?disabled=${this.busy}>Delete</button>`
            : nothing}
          <span class="spacer"></span>
          <button type="button" @click=${this.close}>Cancel</button>
          <button type="submit" class="primary" ?disabled=${!valid || this.busy || this.photoBusy}>
            ${item ? "Save" : "Add"}
          </button>
        </footer>
      </form>
    </dialog>`;
  }

  static override styles = [
    sharedStyles,
    css`
      dialog {
        width: min(860px, calc(100vw - 24px));
        max-height: calc(100vh - 24px);
        padding: 0;
        border: none;
        border-radius: var(--ha-dialog-border-radius, 24px);
        background: var(--card-background-color);
        color: var(--primary-text-color);
      }
      dialog::backdrop {
        background: rgba(0, 0, 0, 0.5);
      }
      form {
        display: flex;
        flex-direction: column;
        max-height: calc(100vh - 24px);
      }
      header {
        padding: 20px 24px 8px;
      }
      h2 {
        margin: 0;
        font-size: 1.4rem;
        font-weight: 400;
      }
      .body {
        display: grid;
        grid-template-columns: 260px 1fr;
        gap: 24px;
        padding: 8px 24px 16px;
        overflow: auto;
      }
      .fields {
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .pair {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
      }
      .photo wardrobe-photo {
        aspect-ratio: 3 / 4;
        border-radius: 12px;
      }
      .photo-actions {
        display: flex;
        flex-direction: column;
        gap: 8px;
        margin-top: 10px;
      }
      .upload {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 36px;
        border-radius: 18px;
        border: 1px solid var(--primary-color);
        color: var(--primary-color);
        cursor: pointer;
      }
      .upload input {
        position: absolute;
        inset: 0;
        opacity: 0;
        cursor: pointer;
      }
      .url input {
        flex: 1;
        min-width: 0;
      }
      .hint {
        font-size: 0.8rem;
      }
      button.link {
        align-self: flex-start;
        border: none;
        padding: 0;
        min-height: 0;
        color: var(--primary-color);
        background: none;
      }
      .colours {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }
      button.colour {
        width: 28px;
        min-height: 28px;
        height: 28px;
        padding: 0;
        border-radius: 50%;
        border: 1px solid var(--divider-color);
        background: var(--swatch);
      }
      button.colour:hover:not(:disabled) {
        background: var(--swatch);
        transform: scale(1.1);
      }
      button.colour.selected {
        outline: 3px solid var(--primary-color);
        outline-offset: 2px;
      }
      .refusal {
        margin: 0;
        padding: 8px 24px;
      }
      footer {
        display: flex;
        gap: 8px;
        padding: 12px 24px 20px;
        border-top: 1px solid var(--divider-color);
      }
      .spacer {
        flex: 1;
      }
      @media (max-width: 640px) {
        .body {
          grid-template-columns: 1fr;
        }
        .photo wardrobe-photo {
          aspect-ratio: 4 / 3;
        }
        .pair {
          grid-template-columns: 1fr;
        }
      }
    `,
  ];
}

define("wardrobe-item-dialog", WardrobeItemDialog);
