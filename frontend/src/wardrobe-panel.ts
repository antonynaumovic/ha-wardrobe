// The Wardrobe sidebar panel: keeps the catalogue subscription open and switches between the three views.

import { LitElement, css, html, nothing, type PropertyValues } from "lit";

import { WardrobeApi } from "./api";
import { errorText } from "./format";
import "./items-view";
import "./lists-view";
import "./locations-view";
import { sharedStyles } from "./styles";
import type { Catalogue, HomeAssistant } from "./types";
import { ERROR_EVENT } from "./view-base";

type Tab = "items" | "locations" | "lists";

const TABS: { id: Tab; label: string }[] = [
  { id: "items", label: "Items" },
  { id: "locations", label: "Locations" },
  { id: "lists", label: "Lists" },
];

const TOAST_MS = 6000;

class WardrobePanel extends LitElement {
  static override properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    catalogue: { state: true },
    tab: { state: true },
    failure: { state: true },
    toast: { state: true },
  };

  hass?: HomeAssistant;
  narrow = false;
  protected catalogue?: Catalogue;
  protected tab: Tab = "items";
  /** Why the catalogue could not be loaded at all. */
  protected failure?: string;
  protected toast?: string;

  private readonly api = new WardrobeApi(() => this.hass!);
  private unsubscribe?: Promise<() => Promise<void>>;
  private toastTimer?: number;

  override connectedCallback(): void {
    super.connectedCallback();
    this.addEventListener(ERROR_EVENT, this.showToast as EventListener);
    if (this.hass) {
      this.subscribe();
    }
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    this.removeEventListener(ERROR_EVENT, this.showToast as EventListener);
    void this.unsubscribe?.then((unsubscribe) => unsubscribe()).catch(() => undefined);
    this.unsubscribe = undefined;
  }

  protected override willUpdate(changed: PropertyValues): void {
    if (changed.has("hass") && this.hass && !this.unsubscribe && this.isConnected) {
      void this.hass.loadBackendTranslation("exceptions", "wardrobe");
      this.subscribe();
    }
  }

  private subscribe(): void {
    if (this.unsubscribe) {
      return;
    }
    this.failure = undefined;
    this.unsubscribe = this.api.subscribe((catalogue) => (this.catalogue = catalogue));
    this.unsubscribe.catch((error) => {
      this.unsubscribe = undefined;
      this.failure = errorText(this.hass!, error);
    });
  }

  private readonly showToast = (event: CustomEvent<string>): void => {
    this.toast = event.detail;
    window.clearTimeout(this.toastTimer);
    this.toastTimer = window.setTimeout(() => (this.toast = undefined), TOAST_MS);
  };

  private renderView() {
    if (this.failure) {
      return html`<div class="message">
        <p class="error">${this.failure}</p>
        <button @click=${() => this.subscribe()}>Try again</button>
      </div>`;
    }
    if (!this.catalogue || !this.hass) {
      return html`<p class="message muted">Loading…</p>`;
    }
    const props = { hass: this.hass, api: this.api, catalogue: this.catalogue, narrow: this.narrow };
    switch (this.tab) {
      case "locations":
        return html`<wardrobe-locations-view .hass=${props.hass} .api=${props.api} .catalogue=${props.catalogue}
          ?narrow=${props.narrow}></wardrobe-locations-view>`;
      case "lists":
        return html`<wardrobe-lists-view .hass=${props.hass} .api=${props.api} .catalogue=${props.catalogue}
          ?narrow=${props.narrow}></wardrobe-lists-view>`;
      default:
        return html`<wardrobe-items-view .hass=${props.hass} .api=${props.api} .catalogue=${props.catalogue}
          ?narrow=${props.narrow}></wardrobe-items-view>`;
    }
  }

  protected override render() {
    return html`
      <header>
        <div class="toolbar">
          <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
          <h1>Wardrobe</h1>
        </div>
        <nav role="tablist">
          ${TABS.map(
            (tab) => html`<button
              role="tab"
              aria-selected=${tab.id === this.tab}
              class=${tab.id === this.tab ? "active" : ""}
              @click=${() => (this.tab = tab.id)}
            >
              ${tab.label}
            </button>`,
          )}
        </nav>
      </header>
      <main>${this.renderView()}</main>
      ${this.toast
        ? html`<div class="toast" role="alert">
            <span>${this.toast}</span>
            <button @click=${() => (this.toast = undefined)} aria-label="Dismiss">✕</button>
          </div>`
        : nothing}
    `;
  }

  static override styles = [
    sharedStyles,
    css`
      :host {
        display: block;
        min-height: 100vh;
        background: var(--primary-background-color);
      }
      header {
        position: sticky;
        top: 0;
        z-index: 2;
        background: var(--app-header-background-color, var(--primary-color));
        color: var(--app-header-text-color, var(--text-primary-color, #fff));
        border-bottom: var(--app-header-border-bottom, none);
      }
      .toolbar {
        display: flex;
        align-items: center;
        height: 56px;
        padding: 0 12px;
        gap: 8px;
      }
      h1 {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 400;
      }
      nav {
        display: flex;
        padding: 0 8px;
      }
      nav button {
        min-height: 44px;
        border: none;
        border-radius: 0;
        border-bottom: 2px solid transparent;
        color: inherit;
        opacity: 0.75;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.85rem;
      }
      nav button:hover:not(:disabled) {
        background: rgba(255, 255, 255, 0.08);
      }
      nav button.active {
        opacity: 1;
        border-bottom-color: currentColor;
      }
      main {
        padding: 16px;
        max-width: 1400px;
        margin: 0 auto;
      }
      .message {
        padding: 48px 16px;
        text-align: center;
      }
      .toast {
        position: fixed;
        left: 50%;
        bottom: 24px;
        z-index: 10;
        transform: translateX(-50%);
        display: flex;
        align-items: center;
        gap: 12px;
        max-width: calc(100vw - 32px);
        padding: 10px 10px 10px 16px;
        border-radius: 8px;
        background: var(--secondary-text-color, #333);
        color: var(--primary-background-color, #fff);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
      }
      .toast button {
        min-height: 28px;
        padding: 0 8px;
        border: none;
        color: inherit;
      }
    `,
  ];
}

customElements.define("wardrobe-panel", WardrobePanel);
