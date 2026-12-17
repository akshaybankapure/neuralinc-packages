import { getModule, readJson } from "./data.js";
import type { ModuleName } from "./types.js";

type AliasIndex = Record<string, string[]>;
type IdIndex = Record<string, { module: string; path: string; name: string | null }>;

/** Normalise text the same way the alias index was built (NFKC, lower-case, collapse separators). */
export function normalise(text: string): string {
  return text.normalize("NFKC").toLowerCase().trim().replace(/[\s.\-_/]+/g, " ").trim();
}

function aliasIndex(): AliasIndex {
  return readJson<AliasIndex>("generated/alias_index.json");
}

function idIndex(): IdIndex {
  return readJson<IdIndex>("generated/id_index.json");
}

/** Exact alias lookup: printed label → canonical ids (charges, fields, units, docs, lexicon terms…). */
export function lookupAlias(label: string): string[] {
  return aliasIndex()[normalise(label)] ?? [];
}

/**
 * Find every known alias inside a piece of text (n-grams up to `maxWords`).
 * Returns ids with the phrases that matched them.
 */
export function findAliases(text: string, maxWords = 4): Map<string, string[]> {
  const idx = aliasIndex();
  const words = normalise(text).split(" ").filter(Boolean);
  const out = new Map<string, string[]>();
  for (let i = 0; i < words.length; i++) {
    for (let n = maxWords; n >= 1; n--) {
      if (i + n > words.length) continue;
      const phrase = words.slice(i, i + n).join(" ");
      if (phrase.length < 2) continue;
      const ids = idx[phrase];
      if (!ids) continue;
      for (const id of ids) {
        const list = out.get(id) ?? [];
        if (!list.includes(phrase)) list.push(phrase);
        out.set(id, list);
      }
    }
  }
  return out;
}

const FILE_TO_MODULE: Record<string, ModuleName> = {
  "_registry.json": "registry",
  "01_business_profile.json": "business_profile",
  "02_tax_india.json": "tax_india",
  "03_documents.json": "documents",
  "04_units_and_fields.json": "units_and_fields",
  "05_universal_charges.json": "universal_charges",
  "06_states.json": "states",
  "07_hsn_vertical_map.json": "hsn_vertical_map",
  "08_regional_lexicon.json": "regional_lexicon",
  "09_combination_engine.json": "combination_engine",
};

function walkPath(root: unknown, path: string): unknown {
  // path like $.charge_elements[3].calc or registry block name
  const tokens = path.replace(/^\$\.?/, "").match(/[^.[\]]+|\[\d+\]/g) ?? [];
  let node: unknown = root;
  for (const t of tokens) {
    if (node == null) return undefined;
    node = t.startsWith("[") ? (node as unknown[])[Number(t.slice(1, -1))] : (node as Record<string, unknown>)[t];
  }
  return node;
}

/** Fetch the full object behind any id (e.g. `chg.cash_discount`, `doc.lorry_receipt`, `chg.jewellery_bullion.making_charge`). */
export function getById<T = Record<string, unknown>>(id: string): T | undefined {
  const entry = idIndex()[id];
  if (!entry) return undefined;
  if (entry.module === "_registry.json") {
    return { id, name: entry.name, registry_block: entry.path } as T;
  }
  const data = entry.module.startsWith("verticals/")
    ? readJson(`modules/${entry.module}`)
    : getModule(FILE_TO_MODULE[entry.module] as ModuleName);
  return walkPath(data, entry.path) as T | undefined;
}

/** Display name for an id, from the id index. */
export function nameOf(id: string): string | undefined {
  return idIndex()[id]?.name ?? undefined;
}

/** Vertical an id belongs to, for nested ids like `chg.cement_building_materials.unloading`. */
export function verticalOfId(id: string): string | undefined {
  const parts = id.split(".");
  if (parts[0] === "vert") return `vert.${parts[1]}`;
  if (parts.length >= 3) {
    const v = `vert.${parts[1]}`;
    if (idIndex()[v]) return v;
  }
  return undefined;
}
