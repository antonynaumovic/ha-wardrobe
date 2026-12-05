// The editable lists: Types with their Subtypes, Patterns, Fits, Materials and Brands. Add, rename, Merge, delete.

import { css, html, nothing } from "lit";
import { live } from "lit/directives/live.js";

import { define } from "./define";
import { sharedStyles } from "./styles";
import type { ListEntry, ListKind } from "./types";
import { WardrobeView, byName } from "./view-base";

const FIELD: Record<ListKind, `${ListKind}_id`> = {
  type: "type_id",
  subtype: "subtype_id",
  pattern: "pattern_id",
  fit: "fit_id",
  material: "material_id",
  brand: "brand_id",
};

const NOUN: Record<ListKind, string> = {
  type: "type",
  subtype: "subtype",
  pattern: "pattern",
  fit: "fit",
  material: "material",
  brand: "brand",
};

/** Which entry is being renamed, or which list (and Type, for a Subtype) is getting a new one. */
interface Editing {
  kind: ListKind;
  id?: string;
  parentId?: string | null;
  name: string;
}

export class WardrobeListsView extends WardrobeView {
  static override properties = {
    ...WardrobeView.properties,
    editing: { state: true },
    mergeTargets: { state: true },
  };

  protected editing: Editing | null = null;
  protected mergeTargets: Record<string, string> = {};

  private uses(kind: ListKind, id: string): number {
    const field = FIELD[kind];
    return this.catalogue.items.filter((item) => item[field] === id).length;
  }

  private async saveEditing(event: Event): Promise<void> {
    event.preventDefault();
    const editing = this.editing;
    if (!editing?.name.trim()) {
      return;
    }
    const saved = editing.id
      ? await this.run(() => this.api.renameListEntry(editing.kind, editing.id!, editing.name))
      : await this.run(() => this.api.addListEntry(editing.kind, editing.name, editing.parentId ?? null));
    if (saved) {
      this.editing = null;
    }
  }

  private async merge(kind: ListKind, entry: ListEntry): Promise<void> {
    const targetId = this.mergeTargets[`${kind}:${entry.id}`];
    const target = this.catalogue.lists[kind].find((candidate) => candidate.id === targetId);
    if (!target) {
      return;
    }
    const subtypes = kind === "type" ? " Its subtypes move across too." : "";
    if (!confirm(`Merge ${entry.name} into ${target.name}? Every item that is ${entry.name} becomes ${target.name}.${subtypes}`)) {
      return;
    }
    await this.run(() => this.api.mergeListEntry(kind, entry.id, target.id));
  }

  private async deleteEntry(kind: ListKind, entry: ListEntry): Promise<void> {
    const subtypes = kind === "type" ? " Its subtypes are deleted with it." : "";
    if (confirm(`Delete the ${NOUN[kind]} ${entry.name}?${subtypes}`)) {
      await this.run(() => this.api.deleteListEntry(kind, entry.id));
    }
  }

  private nameForm(placeholder: string) {
    const editing = this.editing!;
    return html`<form class="row name-form" @submit=${this.saveEditing}>
      <input
        required
        placeholder=${placeholder}
        .value=${editing.name}
        @input=${(event: Event) => (this.editing = { ...editing, name: (event.target as HTMLInputElement).value })}
        @keydown=${(event: KeyboardEvent) => event.key === "Escape" && (this.editing = null)}
      />
      <button type="button" @click=${() => (this.editing = null)}>Cancel</button>
      <button type="submit" class="primary" ?disabled=${!editing.name.trim()}>Save</button>
    </form>`;
  }

  private renderEntry(kind: ListKind, entry: ListEntry, targets: ListEntry[]) {
    if (this.editing?.kind === kind && this.editing.id === entry.id) {
      return html`<li>${this.nameForm(entry.name)}</li>`;
    }
    const uses = this.uses(kind, entry.id);
    const key = `${kind}:${entry.id}`;
    const target = this.mergeTargets[key] ?? "";
    const others = targets.filter((other) => other.id !== entry.id);
    return html`<li class="entry">
      <span class="name">${entry.name}</span>
      <span class="muted uses">${uses === 1 ? "1 item" : `${uses} items`}</span>
      <span class="row actions">
        <button @click=${() => (this.editing = { kind, id: entry.id, name: entry.name })}>Rename</button>
        ${others.length
          ? html`<select
                aria-label="Merge ${entry.name} into"
                @change=${(event: Event) =>
                  (this.mergeTargets = { ...this.mergeTargets, [key]: (event.target as HTMLSelectElement).value })}
              >
                <option value="" .selected=${live(!target)}>Merge into…</option>
                ${others.map((other) => html`<option value=${other.id} .selected=${live(other.id === target)}>${other.name}</option>`)}
              </select>
              <button ?disabled=${!target} @click=${() => this.merge(kind, entry)}>Merge</button>`
          : nothing}
        <button
          class="danger"
          ?disabled=${uses > 0}
          title=${uses ? "Items use it: merge it into another entry instead" : ""}
          @click=${() => this.deleteEntry(kind, entry)}
        >
          Delete
        </button>
      </span>
    </li>`;
  }

  private addButton(kind: ListKind, parentId: string | null, text: string) {
    const adding = this.editing && !this.editing.id && this.editing.kind === kind && (this.editing.parentId ?? null) === parentId;
    return adding
      ? this.nameForm(`New ${NOUN[kind]}`)
      : html`<button class="add" @click=${() => (this.editing = { kind, parentId, name: "" })}>${text}</button>`;
  }

  private renderTypes() {
    const types = byName(this.catalogue.lists.type);
    const subtypes = byName(this.catalogue.lists.subtype);
    const typeNames = new Map(types.map((type) => [type.id, type.name]));
    // Subtype names repeat across Types, so a merge target says which Type it belongs to.
    const subtypeTargets = byName(
      subtypes.map((subtype) => ({ ...subtype, name: `${typeNames.get(subtype.parent_id ?? "")} › ${subtype.name}` })),
    );
    return html`<section class="card">
      <h3>Types and subtypes</h3>
      <ul>
        ${types.map(
          (type) => html`${this.renderEntry("type", type, types)}
            <li class="nested">
              <ul>
                ${subtypes
                  .filter((subtype) => subtype.parent_id === type.id)
                  .map((subtype) => this.renderEntry("subtype", subtype, subtypeTargets))}
                <li>${this.addButton("subtype", type.id, `Add a subtype of ${type.name}`)}</li>
              </ul>
            </li>`,
        )}
      </ul>
      ${this.addButton("type", null, "Add type")}
    </section>`;
  }

  private renderFlat(kind: Exclude<ListKind, "type" | "subtype">, title: string) {
    const entries = byName(this.catalogue.lists[kind]);
    return html`<section class="card">
      <h3>${title}</h3>
      <ul>
        ${entries.map((entry) => this.renderEntry(kind, entry, entries))}
      </ul>
      ${this.addButton(kind, null, `Add ${NOUN[kind]}`)}
    </section>`;
  }

  protected override render() {
    return html`<div class="columns">
      ${this.renderTypes()}
      <div class="stack">
        ${this.renderFlat("pattern", "Patterns")} ${this.renderFlat("fit", "Fits")}
        ${this.renderFlat("material", "Materials")} ${this.renderFlat("brand", "Brands")}
      </div>
    </div>`;
  }

  static override styles = [
    sharedStyles,
    css`
      :host {
        display: block;
      }
      .columns {
        display: grid;
        grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
        gap: 16px;
        align-items: start;
      }
      .stack {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }
      section {
        padding: 8px 16px 16px;
      }
      h3 {
        margin: 8px 0;
        font-weight: 500;
      }
      ul {
        margin: 0 0 8px;
        padding: 0;
        list-style: none;
      }
      .nested > ul {
        margin: 0 0 8px 24px;
        border-left: 2px solid var(--divider-color);
        padding-left: 12px;
      }
      .entry {
        display: grid;
        grid-template-columns: 1fr auto;
        gap: 4px 12px;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid var(--divider-color);
      }
      .nested .entry {
        border-bottom: none;
        padding: 4px 0;
      }
      .name {
        font-weight: 500;
      }
      .uses {
        font-size: 0.85rem;
      }
      .actions {
        grid-column: 1 / -1;
        gap: 6px;
      }
      .actions button,
      .actions select {
        min-height: 30px;
        font-size: 0.85rem;
      }
      button.add {
        border-style: dashed;
        margin: 6px 0;
      }
      .name-form {
        margin: 6px 0;
      }
      .name-form input {
        flex: 1;
        min-width: 140px;
      }
      @media (max-width: 900px) {
        .columns {
          grid-template-columns: 1fr;
        }
      }
    `,
  ];
}

define("wardrobe-lists-view", WardrobeListsView);
