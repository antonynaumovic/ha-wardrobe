// An Item's Photo, or a hanger on its Main colour while it has none.

import { LitElement, css, html, nothing, type PropertyValues } from "lit";

import { define } from "./define";
import type { WardrobeApi } from "./api";
import { COLOUR_SWATCHES } from "./format";

const HANGER =
  "M12 4a2.5 2.5 0 0 0-2.5 2.5h1.5a1 1 0 1 1 1.6.8c-.9.6-1.35 1.2-1.35 2.2v.4L2.7 15.2A1.5 1.5 0 0 0 3.5 18h17a1.5 1.5 0 0 0 .8-2.8l-8.55-5.3v-.4c0-.4.2-.7.75-1.1A2.5 2.5 0 0 0 12 4Zm0 7.2 7.6 4.8H4.4Z";

export class WardrobePhoto extends LitElement {
  static override properties = {
    api: { attribute: false },
    photoId: { attribute: false },
    colour: { attribute: false },
    full: { type: Boolean },
    src: { state: true },
    visible: { state: true },
  };

  api?: WardrobeApi;
  photoId: string | null = null;
  colour = "grey";
  full = false;
  protected src?: string;
  /**
   * Whether the Photo is on screen or close to it. An address is signed only then and loaded at once: one that waited
   * for `loading="lazy"` could expire first, and Home Assistant counts an expired signature as a failed login.
   */
  protected visible = false;

  private readonly observer = new IntersectionObserver(
    (entries) => (this.visible = entries[entries.length - 1].isIntersecting),
    { rootMargin: "300px" },
  );

  override connectedCallback(): void {
    super.connectedCallback();
    this.observer.observe(this);
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    this.observer.disconnect();
    this.visible = false;
  }

  protected override willUpdate(changed: PropertyValues): void {
    if (changed.has("photoId") || changed.has("api")) {
      this.src = undefined;
    }
  }

  protected override updated(changed: PropertyValues): void {
    if (this.visible && !this.src && (changed.has("photoId") || changed.has("api") || changed.has("visible"))) {
      void this.load();
    }
  }

  private async load(): Promise<void> {
    const photoId = this.photoId;
    if (!photoId || !this.api) {
      return;
    }
    try {
      const src = await this.api.photoUrl(photoId, !this.full);
      if (photoId === this.photoId) {
        this.src = src;
      }
    } catch {
      // The placeholder stays; a Photo that cannot be signed is not worth an error message on every card.
    }
  }

  protected override render() {
    if (this.src) {
      return html`<img src=${this.src} alt="" />`;
    }
    const background = COLOUR_SWATCHES[this.colour] ?? COLOUR_SWATCHES.grey;
    return html`<div class="placeholder" style="--swatch: ${background}">
      ${this.photoId ? nothing : html`<svg viewBox="0 0 24 24" aria-hidden="true"><path d=${HANGER}></path></svg>`}
    </div>`;
  }

  static override styles = css`
    :host {
      display: block;
      overflow: hidden;
      background: var(--secondary-background-color);
    }
    img {
      display: block;
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    .placeholder {
      display: flex;
      width: 100%;
      height: 100%;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, var(--swatch) 0 100%);
      opacity: 0.85;
    }
    svg {
      width: 40%;
      height: 40%;
      fill: rgba(255, 255, 255, 0.85);
      filter: drop-shadow(0 0 1px rgba(0, 0, 0, 0.6));
    }
  `;
}

define("wardrobe-photo", WardrobePhoto);
