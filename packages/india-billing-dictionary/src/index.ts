// SPDX-License-Identifier: AGPL-3.0-or-later
export {
  MODULE_FILES,
  clearCache,
  getDataDir,
  getModule,
  getRegistry,
  getVertical,
  listVerticals,
  loadAll,
  readJson,
  setDataDir,
} from "./data.js";
export { PAN_HOLDER_TYPES, findGstins, gstinCheckChar, isValidGstin, parseGstin, stateIdFromCode } from "./gstin.js";
export type { GstinInfo } from "./gstin.js";
export { hsnToVerticals, requiredHsnDigits } from "./hsn.js";
export type { HsnMatch } from "./hsn.js";
export { findAliases, getById, lookupAlias, nameOf, normalise, verticalOfId } from "./lookup.js";
export { getState, listStates, stateFromGstin, stateFromPin, usesUtgst } from "./states.js";
export {
  CESS_END_DATE,
  GST_2_0_DATE,
  UTGST_STATE_CODES,
  apparelGstRate,
  backCalculate,
  compensationCessAllowed,
  isIntraState,
  isValidGstRate,
  splitGst,
  validGstRates,
} from "./tax.js";
export type { ApparelRateResult, TaxSplit } from "./tax.js";
export { detect } from "./detect.js";
export { listArchetypes, resolveArchetype, resolveProfile } from "./resolve.js";
export type * from "./types.js";

/** Date the facts in this dictionary were last reviewed. */
export const AS_OF = "2026-12-16";
