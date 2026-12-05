// The parts of Home Assistant's `hass` object the panel uses, and the catalogue as `wardrobe/subscribe` sends it.

export interface HassEntity {
  entity_id: string;
  state: string;
  attributes: Record<string, unknown>;
}

export interface HassArea {
  area_id: string;
  name: string;
}

export interface HomeAssistant {
  connection: {
    addEventListener(event: "disconnected", listener: () => void): void;
    subscribeMessage<T>(callback: (message: T) => void, message: Record<string, unknown>): Promise<() => Promise<void>>;
  };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
  fetchWithAuth(path: string, init?: RequestInit): Promise<Response>;
  localize(key: string, values?: Record<string, unknown>): string;
  loadBackendTranslation(category: string, integration?: string): Promise<unknown>;
  states: Record<string, HassEntity>;
  areas?: Record<string, HassArea>;
}

export type ListKind = "type" | "subtype" | "pattern" | "fit" | "material" | "brand";

export const LIST_KINDS: readonly ListKind[] = ["type", "subtype", "pattern", "fit", "material", "brand"];

export interface Location {
  id: string;
  name: string;
  kind: string;
  area_id: string | null;
  item_count: number;
}

export interface ListEntry {
  id: string;
  name: string;
  parent_id: string | null;
}

export interface Item {
  id: string;
  name: string | null;
  type_id: string;
  subtype_id: string | null;
  owner: string | null;
  main_colour: string;
  accent_colours: string[];
  pattern_id: string | null;
  fit_id: string | null;
  material_id: string | null;
  brand_id: string | null;
  size: string | null;
  photo: string | null;
  location_id: string | null;
  last_moved: string;
  display_name: string;
  retired: boolean;
}

export type ItemFields = Partial<
  Pick<
    Item,
    | "name"
    | "type_id"
    | "subtype_id"
    | "owner"
    | "main_colour"
    | "accent_colours"
    | "pattern_id"
    | "fit_id"
    | "material_id"
    | "brand_id"
    | "size"
    | "photo"
  >
>;

export interface Catalogue {
  locations: Location[];
  items: Item[];
  lists: Record<ListKind, ListEntry[]>;
  colours: string[];
  location_kinds: string[];
}

/** An error from a websocket command or the Photo upload, with the translation the integration gave it. */
export interface WardrobeError {
  code?: string;
  message?: string;
  translation_key?: string;
  translation_domain?: string;
  translation_placeholders?: Record<string, string>;
  placeholders?: Record<string, string>;
}
