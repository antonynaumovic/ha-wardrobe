// How values are shown: colour and kind labels, swatches, dates and translated errors.

import type { HomeAssistant, WardrobeError } from "./types";

// What each palette colour looks like as a swatch.
export const COLOUR_SWATCHES: Record<string, string> = {
  beige: "#d9c8a9",
  black: "#1b1b1b",
  blue: "#2f5fb3",
  brown: "#6b4226",
  burgundy: "#7a1f2b",
  camel: "#c19a6b",
  charcoal: "#3b3f44",
  cream: "#f3ead3",
  gold: "#c9a227",
  green: "#2e7d32",
  grey: "#8c8c8c",
  light_blue: "#9cc7ef",
  navy: "#1f2a4d",
  olive: "#6b6f2a",
  orange: "#e07b24",
  pink: "#e89ab6",
  purple: "#6a3d9a",
  red: "#c62828",
  silver: "#c0c0c0",
  teal: "#00897b",
  white: "#ffffff",
  yellow: "#f2cf3b",
};

/** "light_blue" → "Light blue". */
export function label(value: string): string {
  const text = value.replace(/_/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function formatDate(iso: string, language: string | undefined): string {
  return new Date(iso).toLocaleString(language, { dateStyle: "medium", timeStyle: "short" });
}

/** The integration's own translation of a refusal, or its English message when there is none. */
export function errorText(hass: HomeAssistant, error: unknown): string {
  const wardrobeError = error as WardrobeError;
  if (wardrobeError?.translation_key) {
    const domain = wardrobeError.translation_domain ?? "wardrobe";
    const translated = hass.localize(
      `component.${domain}.exceptions.${wardrobeError.translation_key}.message`,
      wardrobeError.translation_placeholders ?? wardrobeError.placeholders,
    );
    if (translated) {
      return translated;
    }
  }
  return wardrobeError?.message ?? String(error);
}
