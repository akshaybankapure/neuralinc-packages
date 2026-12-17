import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import type { ModuleName, Registry, Vertical } from "./types.js";

/** File name of each core module under `modules/`. */
export const MODULE_FILES: Record<ModuleName, string> = {
  registry: "_registry.json",
  business_profile: "01_business_profile.json",
  tax_india: "02_tax_india.json",
  documents: "03_documents.json",
  units_and_fields: "04_units_and_fields.json",
  universal_charges: "05_universal_charges.json",
  states: "06_states.json",
  hsn_vertical_map: "07_hsn_vertical_map.json",
  regional_lexicon: "08_regional_lexicon.json",
  combination_engine: "09_combination_engine.json",
};

function findPackageRoot(): string {
  // dist/index.(c)js → package root is one level up; src/ during tests is also one level up.
  let dir = dirname(fileURLToPath(import.meta.url));
  for (let i = 0; i < 4; i++) {
    if (existsSync(join(dir, "modules", "_registry.json"))) return dir;
    dir = dirname(dir);
  }
  throw new Error("india-billing-dictionary: could not locate the modules/ data folder");
}

let root: string | undefined;
const cache = new Map<string, unknown>();

/** Point the library at a different copy of the data (folder containing modules/ and generated/). */
export function setDataDir(dir: string): void {
  root = resolve(dir);
  cache.clear();
}

/** Absolute path of the data root in use. */
export function getDataDir(): string {
  root ??= findPackageRoot();
  return root;
}

/** Read and cache a JSON file relative to the data root. */
export function readJson<T = unknown>(relPath: string): T {
  const hit = cache.get(relPath);
  if (hit !== undefined) return hit as T;
  const data = JSON.parse(readFileSync(join(getDataDir(), relPath), "utf8")) as T;
  cache.set(relPath, data);
  return data;
}

/** Drop all cached JSON (frees memory after bulk work). */
export function clearCache(): void {
  cache.clear();
}

/** Load a core module by name. */
export function getModule<T = Record<string, unknown>>(name: ModuleName): T {
  return readJson<T>(join("modules", MODULE_FILES[name]));
}

/** The shared ID registry. */
export function getRegistry(): Registry {
  return getModule<Registry>("registry");
}

/** IDs of all 55 verticals, e.g. `vert.jewellery_bullion`. */
export function listVerticals(): string[] {
  return Object.keys(getRegistry().verticals);
}

/** Load one vertical by id (`vert.cement_building_materials`) or short name (`cement_building_materials`). */
export function getVertical(idOrName: string): Vertical {
  const name = idOrName.startsWith("vert.") ? idOrName.slice(5) : idOrName;
  if (!getRegistry().verticals[`vert.${name}`]) throw new Error(`Unknown vertical: ${idOrName}`);
  return readJson<Vertical>(join("modules", "verticals", `${name}.json`));
}

/** Load every module and vertical into one object (≈10 MB in memory). */
export function loadAll(): { modules: Record<ModuleName, unknown>; verticals: Record<string, Vertical> } {
  const modules = {} as Record<ModuleName, unknown>;
  for (const name of Object.keys(MODULE_FILES) as ModuleName[]) modules[name] = getModule(name);
  const verticals: Record<string, Vertical> = {};
  for (const id of listVerticals()) verticals[id] = getVertical(id);
  return { modules, verticals };
}
