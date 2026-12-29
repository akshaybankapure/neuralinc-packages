# @neuralinc1/india-billing-dictionary

A machine-readable dictionary of how Indian businesses bill, plus helpers to use it.

- **Taxes**: GST 2.0 slabs (5/18/40 + 0.25/1.5/3), place of supply, RCM, composition, e-invoice, e-way bill,
  GST TDS/TCS, income-tax TDS/TCS with both 1961-Act and 2025-Act references, customs, non-GST levies.
- **55 industries**: jewellery (wastage, making, HUID), cement & building materials (FOR, freight, unloading),
  logistics (LR/bilty, airway bills, bills of lading), mandi trade (arhat, hamali, market fee), pharma, FMCG distribution,
  restaurants, hotels, utilities, services… ≈2,700 charge types and ≈2,700 bill fields, each with formulas, GST treatment,
  validation rules, and 329 worked invoices.
- **36 states/UTs**: GST code, SGST/UTGST, intra-state e-way bill limits, fuel VAT, liquor regime, electricity duty,
  stamp duty, mandi fees, professional tax, road tax, local units and billing habits.
- **Recognition**: 92 document types, 119 units (GST UQC + tola, maund, brass, bigha…), 678 trade terms in 14
  Indian languages, 304 abbreviations, 33,000-entry alias index.
- **Mix & match**: business profiles (scale × registration × roles × industries × channels × states), 86 ready-made
  archetypes, conflict rules and detection scoring.

Facts are as of **16 Dec 2026**. Anything that changes often is tagged `"confidence": "verify"` — check the current
CBIC/CBDT notification before using it for filing. This is a parsing/validation aid, not tax advice.

## Install

```bash
npm install @neuralinc1/india-billing-dictionary
```

```bash
pnpm add @neuralinc1/india-billing-dictionary
```

Node ≥ 20. Works with `import` and `require`. No runtime dependencies.

## Quick start

```js
import {
  detect, resolveProfile, parseGstin, hsnToVerticals, splitGst,
  apparelGstRate, lookupAlias, getById, getVertical, getState,
} from "@neuralinc1/india-billing-dictionary";

// 1. What kind of bill is this?
const d = detect({ text: ocrText });
// → { primary_vertical: "vert.jewellery_bullion", state: { value: "state.MH" }, gst_registration: {...}, verticals: [...], matched_ids: [...] }

// 2. What applies to this business?
const r = resolveProfile({
  scale: "scale.micro",
  gst_registration: ["gstreg.regular"],
  roles: ["role.dealer", "role.retailer"],
  verticals: ["vert.cement_building_materials", "vert.hardware_paints_sanitary_tiles_plywood"],
  customer_types: ["cust.b2b_registered", "cust.b2c_consumer"],
  states: ["state.MH"],
  aato_inr: 3_00_00_000,
});
// → documents, charges, fields, taxes, compliance, validation_rules, conflicts, notes, state_overlays

// 3. Map printed labels to canonical ids
lookupAlias("C.D.");                       // ["chg.cash_discount", ...]
getById("chg.jewellery_bullion.making_charge"); // full charge definition: aliases, formula, GST treatment

// 4. Tax helpers
parseGstin("27AAPFU0939F1ZV");             // { valid: true, state_id: "state.MH", constitution: "const.partnership", ... }
hsnToVerticals("71131910");                // { verticals: ["vert.jewellery_bullion"], matched_prefix: "7113", ... }
splitGst({ taxableValue: 1000, ratePct: 18, supplierStateCode: "27", placeOfSupplyCode: "27" }); // CGST 90 + SGST 90
apparelGstRate({ inclusivePricePerPiece: 2800 }); // 18% (circular ₹2,625.01–₹2,950 band defaults to 18%)
```

## API

| Function | What it does |
|---|---|
| `detect({ text?, lines? })` | Scores industries (multi-label), state, GST registration type; returns evidence |
| `resolveProfile(profile)` | Layers national tax → registration → roles → industries → channels → state → turnover; returns everything that applies plus conflicts |
| `listArchetypes()`, `resolveArchetype(id, extra?)` | 86 ready-made profiles (village kirana, Surat textile trader, Punjab arhatiya…) |
| `getVertical(id)`, `listVerticals()` | One industry file / all industry ids |
| `getModule(name)`, `getRegistry()`, `loadAll()` | Raw modules (`tax_india`, `states`, `documents`, `units_and_fields`, `universal_charges`, `regional_lexicon`, `combination_engine`, …) |
| `lookupAlias(label)`, `findAliases(text)` | Printed label / free text → canonical ids |
| `getById(id)`, `nameOf(id)`, `verticalOfId(id)` | Resolve any id to its full object |
| `parseGstin`, `isValidGstin`, `findGstins`, `gstinCheckChar` | GSTIN format, state, embedded PAN, checksum |
| `getState`, `listStates`, `stateFromGstin`, `stateFromPin`, `usesUtgst` | State data by id, ISO code, GST code, GSTIN or PIN |
| `hsnToVerticals(code)`, `requiredHsnDigits(aato)` | HSN/SAC → industries; 4 vs 6 digits |
| `splitGst`, `backCalculate`, `isIntraState` | CGST/SGST/UTGST/IGST split, inclusive-price back-calculation |
| `isValidGstRate(rate, date)`, `validGstRates(date)`, `compensationCessAllowed(date, goods)` | Date-aware rate checks (12%/28% gone from 22 Sep 2025; cess gone from 1 Feb 2026). A date string without a time zone is used as written; a `Date` or a zoned string counts as the date in India at that moment |
| `apparelGstRate(...)` | ₹2,500-per-piece rule for apparel/footwear |
| `setDataDir(dir)`, `clearCache()` | Use a different data copy; free memory |

Everything is typed (`Vertical`, `ChargeElement`, `Field`, `BusinessProfile`, `ResolvedProfile`, `DetectResult`, …).

## Using the raw JSON

All data ships in the package and can be imported directly:

```js
import cement from "@neuralinc1/india-billing-dictionary/modules/verticals/cement_building_materials.json" with { type: "json" };
import states from "@neuralinc1/india-billing-dictionary/modules/06_states.json" with { type: "json" };
```

```
modules/
  _registry.json             every shared id
  01_business_profile.json   scales, constitutions, GST registration types, roles, role combos, channels, customer types
  02_tax_india.json          GST, RCM, composition, e-invoice, e-way bill, TDS/TCS, customs, non-GST levies, MSME
  03_documents.json          92 documents with mandatory fields & detection
  04_units_and_fields.json   119 units + canonical header/line fields
  05_universal_charges.json  85 cross-industry charges + computation conventions
  06_states.json             state-by-state rules
  07_hsn_vertical_map.json   HSN/SAC prefix → industries
  08_regional_lexicon.json   multilingual trade terms, phrases, abbreviations, numerals
  09_combination_engine.json resolution layers, conflicts, rules, archetypes, detection, PIN → state
  verticals/*.json           55 industries
generated/
  alias_index.json           normalised alias → ids
  id_index.json              id → module + path
  detection_index.json       per-industry detection signals
SCHEMA.md                    object shapes and id conventions
```

## Development

The data is authored in this repo (Python generators in `tools/`, validated by `build.py`); the library is TypeScript.

```bash
npm run build:data   # python3 build.py → validates modules, writes generated/
npm run build        # tsup → dist/ (ESM + CJS + .d.ts)
npm test             # node --test
```

`prepublishOnly` runs typecheck, build and tests. From the monorepo root, `npm test --workspace packages/india-billing-dictionary` does the same.

## License

Copyright (C) 2026 the india-billing-dictionary authors.

This program and its data are free software: you can redistribute them and/or modify them under the terms of the
GNU Affero General Public License as published by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version. They are distributed in the hope that they will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See
[LICENSE](LICENSE) for the full text (SPDX: `AGPL-3.0-or-later`).

In short: if you modify this package and let people use it over a network (for example in a SaaS product), you must
offer those users the source of your modified version under the same license.

This license applies to this package only. Other packages in the
[neuralinc-packages](https://github.com/akshaybankapure/neuralinc-packages) repository have their own licenses.
