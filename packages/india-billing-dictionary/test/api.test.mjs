import assert from "node:assert/strict";
import { test } from "node:test";
import * as lib from "../dist/index.js";

test("registry and verticals load", () => {
  const reg = lib.getRegistry();
  assert.equal(Object.keys(reg.verticals).length, 55);
  assert.equal(lib.listVerticals().length, 55);
  const v = lib.getVertical("jewellery_bullion");
  assert.equal(v.id, "vert.jewellery_bullion");
  assert.ok(v.charge_elements.length > 20);
  assert.deepEqual(lib.getVertical("vert.jewellery_bullion"), v);
  assert.throws(() => lib.getVertical("not_a_vertical"));
});

test("GSTIN checksum, decoding and search", () => {
  // widely published sample GSTIN (independent cross-check of the checksum algorithm)
  assert.equal(lib.gstinCheckChar("27AAPFU0939F1Z"), "V");
  assert.equal(lib.parseGstin("27AAPFU0939F1ZV").valid, true);
  const g = lib.parseGstin("29AAACB1234C1ZB");
  assert.equal(g.valid, true);
  assert.equal(g.state_id, "state.KA");
  const bad = lib.parseGstin("29AAACB1234C1Z0");
  assert.equal(bad.valid, false);
  assert.match(bad.errors.join(), /checksum/);
  assert.equal(lib.isValidGstin("27ABCDE1234F1Z0X"), false);
  assert.deepEqual(lib.findGstins("GSTIN: 29AAACB1234C1ZB, buyer 29AAACB1234C1ZB"), ["29AAACB1234C1ZB"]);
  const p = lib.parseGstin(`27AAAPL1234C1Z${lib.gstinCheckChar("27AAAPL1234C1Z")}`);
  assert.equal(p.valid, true);
  assert.equal(p.constitution, "const.proprietorship");
});

test("states by id, code, GSTIN, PIN", () => {
  assert.equal(lib.getState("state.MH").gst_state_code, "27");
  assert.equal(lib.getState("27").id, "state.MH");
  assert.equal(lib.getState("mh").id, "state.MH");
  assert.equal(lib.stateFromGstin("29AAACB1234C1ZB").id, "state.KA");
  assert.equal(lib.stateFromPin("400001").id, "state.MH");
  assert.equal(lib.stateFromPin("160017").id, "state.CH");
  assert.equal(lib.usesUtgst("04"), true);
  assert.equal(lib.usesUtgst("07"), false);
  assert.equal(lib.listStates().length, 38);
});

test("HSN/SAC longest-prefix mapping", () => {
  const j = lib.hsnToVerticals("71131910");
  assert.deepEqual(j.verticals, ["vert.jewellery_bullion"]);
  assert.equal(j.matched_prefix, "7113");
  const c = lib.hsnToVerticals("2523 29");
  assert.ok(c.verticals.includes("vert.cement_building_materials"));
  const s = lib.hsnToVerticals("996511");
  assert.equal(s.type, "sac");
  assert.ok(s.verticals.includes("vert.road_transport_gta"));
  assert.equal(lib.hsnToVerticals("7"), undefined);
  assert.equal(lib.requiredHsnDigits(4_00_00_000), 4);
  assert.equal(lib.requiredHsnDigits(6_00_00_000), 6);
});

test("GST rate validity by date and tax split", () => {
  assert.equal(lib.isValidGstRate(12, "2025-09-21"), true);
  assert.equal(lib.isValidGstRate(12, "2025-09-22"), false);
  assert.equal(lib.isValidGstRate(40, "2026-03-01"), true);
  assert.equal(lib.compensationCessAllowed("2026-01-15", "tobacco_pan_masala"), true);
  assert.equal(lib.compensationCessAllowed("2026-02-01", "tobacco_pan_masala"), false);
  const intra = lib.splitGst({ taxableValue: 1000, ratePct: 18, supplierStateCode: "27", placeOfSupplyCode: "27" });
  assert.deepEqual([intra.cgst, intra.sgst, intra.igst], [90, 90, 0]);
  const ut = lib.splitGst({ taxableValue: 1000, ratePct: 18, supplierStateCode: "4", placeOfSupplyCode: "04" });
  assert.deepEqual([ut.cgst, ut.sgst, ut.utgst], [90, 0, 90]);
  const inter = lib.splitGst({ taxableValue: 1000, ratePct: 5, supplierStateCode: "24", placeOfSupplyCode: "27" });
  assert.equal(inter.igst, 50);
  const sez = lib.splitGst({ taxableValue: 1000, ratePct: 18, supplierStateCode: "27", placeOfSupplyCode: "27", sezRecipient: true });
  assert.equal(sez.type, "inter");
  assert.equal(lib.backCalculate(118, 18), 100);
});

test("tax split rounds each tax to the nearest paisa", () => {
  const split = (taxableValue, ratePct, placeOfSupplyCode) =>
    lib.splitGst({ taxableValue, ratePct, supplierStateCode: "27", placeOfSupplyCode });
  // 2.5% of 100.10 is 2.5025: rounding the 5% total first would give 2.51
  const intra = split(100.1, 5, "27");
  assert.deepEqual([intra.cgst, intra.sgst, intra.total_tax], [2.5, 2.5, 5]);
  // exactly half a paisa (10.075), which binary floating point stores slightly low
  assert.equal(split(201.5, 5, "29").igst, 10.08);
  assert.equal(split(-201.5, 5, "29").igst, -10.08);
  assert.ok(Object.is(split(-0.01, 5, "29").igst, 0));
  // compare with exact integer arithmetic (amounts in paise)
  for (let paise = 1; paise <= 20_000; paise++) {
    for (const rate of [0.25, 5, 18, 40]) {
      const scaled = paise * rate * 4; // an integer: tax in paise * 400
      const value = paise / 100;
      assert.equal(split(value, rate, "29").igst, Math.floor((scaled + 200) / 400) / 100, `IGST ${rate}% of ${value}`);
      assert.equal(split(value, rate, "27").cgst, Math.floor((scaled + 400) / 800) / 100, `CGST at ${rate}% of ${value}`);
    }
  }
});

test("apparel ₹2,500 rule with 18% default in the circular band", () => {
  assert.equal(lib.apparelGstRate({ valuePerPiece: 2500 }).rate_pct, 5);
  assert.equal(lib.apparelGstRate({ valuePerPiece: 2500.01 }).rate_pct, 18);
  assert.equal(lib.apparelGstRate({ inclusivePricePerPiece: 2625 }).rate_pct, 5);
  const band = lib.apparelGstRate({ inclusivePricePerPiece: 2800 });
  assert.equal(band.rate_pct, 18);
  assert.equal(band.band_default, true);
  assert.equal(lib.apparelGstRate({ inclusivePricePerPiece: 2950.01 }).band_default, false);
});

test("alias lookup and getById", () => {
  assert.ok(lib.lookupAlias("Cash Discount").includes("chg.cash_discount"));
  const making = lib.getById("chg.jewellery_bullion.making_charge");
  assert.equal(making.kind, "charge");
  assert.equal(lib.getById("doc.lorry_receipt").id, "doc.lorry_receipt");
  assert.equal(lib.getById("state.MH").id, "state.MH");
  assert.equal(lib.getById("nope.nothing"), undefined);
  assert.equal(lib.verticalOfId("chg.cement_building_materials.unloading_charge"), "vert.cement_building_materials");
  const found = lib.findAliases("Less: cash discount and hamali charges");
  assert.ok(found.has("chg.cash_discount"));
});

test("detect a jewellery bill", () => {
  const text = `TAX INVOICE  GSTIN: 27AAAPL1234C1Z${lib.gstinCheckChar("27AAAPL1234C1Z")}  Zaveri Bazaar, Mumbai - 400002
    22K Necklace  HSN 7113  Gross Wt 25.400 g  Stone Wt 1.200 g  Net Wt 24.200 g  HUID AB12CD
    Rate/10g 66000  Wastage 8%  Making charges 450/g  CGST 1.5%  SGST 1.5%`;
  const r = lib.detect({ text });
  assert.equal(r.primary_vertical, "vert.jewellery_bullion");
  assert.equal(r.state.value, "state.MH");
  assert.equal(r.gst_registration.value, "gstreg.regular");
});

test("detect from structured lines (cement + transport)", () => {
  const r = lib.detect({ lines: [{ hsn: "252329", description: "PPC cement 50 kg bags", amount: 90000 }, { hsn: "996511", description: "freight", amount: 5000 }] });
  assert.equal(r.primary_vertical, "vert.cement_building_materials");
});

test("detect a composition bill and an unregistered parchi", () => {
  const comp = lib.detect({ text: "BILL OF SUPPLY  GSTIN 29AAACB1234C1ZB  composition taxable person, not eligible to collect tax on supplies" });
  assert.equal(comp.gst_registration.value, "gstreg.composition_goods");
  const nano = lib.detect({ text: "Shree Ganeshay Namah  atta 5 kg 250  chini 2 kg 90  kul 340 baaki" });
  assert.equal(nano.gst_registration.value, "gstreg.unregistered");
});

test("date-aware rate checks use the Indian calendar date in any system time zone", () => {
  const systemZone = process.env.TZ;
  try {
    for (const tz of ["Asia/Kolkata", "UTC", "America/Los_Angeles", "Asia/Tokyo"]) {
      process.env.TZ = tz;
      // Strings without a zone name a calendar date, whatever the format.
      for (const day of ["21 Sep 2025", "09/21/2025", "2025-09-21", "2025-09-21T23:59:59"]) {
        assert.equal(lib.isValidGstRate(12, day), true, `${day} in ${tz}`);
      }
      for (const day of ["22 Sep 2025", "Sep-22-2025", "09/22/2025", "2025-09-22", " 2025-09-22 ", "2025-09-22T00:00", "2025-09-22 23:30:00"]) {
        assert.equal(lib.isValidGstRate(12, day), false, `${day} in ${tz}`);
      }
      // Moments in time: midnight in India on 22 Sep is 18:30 UTC on 21 Sep.
      assert.equal(lib.isValidGstRate(12, new Date("2025-09-21T18:29:59Z")), true, tz);
      assert.equal(lib.isValidGstRate(12, new Date("2025-09-21T18:30:00Z")), false, tz);
      assert.equal(lib.isValidGstRate(12, "2025-09-21T18:29:59.999Z"), true, tz);
      assert.equal(lib.isValidGstRate(12, "2025-09-21T18:30:00.000Z"), false, tz);
      assert.equal(lib.isValidGstRate(12, "2025-09-22T00:00:00+05:30"), false, tz);
      assert.equal(lib.isValidGstRate(12, "Sun, 21 Sep 2025 18:30:00 GMT"), false, tz);
      assert.equal(lib.isValidGstRate(12, new Date("2025-09-21T18:30:00Z").toString()), false, tz);
      assert.equal(lib.compensationCessAllowed("1 Feb 2026", "tobacco_pan_masala"), false, tz);
      assert.throws(() => lib.isValidGstRate(12, "not a date"), RangeError);
      assert.throws(() => lib.isValidGstRate(12, new Date(NaN)), RangeError);
    }
    process.env.TZ = "Asia/Kolkata";
    assert.equal(lib.isValidGstRate(12, new Date(2025, 8, 22)), false);
    assert.equal(lib.isValidGstRate(12, new Date(2025, 8, 21)), true);
  } finally {
    if (systemZone === undefined) delete process.env.TZ;
    else process.env.TZ = systemZone;
  }
});

test("resolve a profile: dealer + retailer, cement + hardware, Maharashtra", () => {
  const r = lib.resolveProfile({
    scale: "scale.micro",
    gst_registration: ["gstreg.regular"],
    roles: ["role.dealer", "role.retailer"],
    verticals: ["vert.cement_building_materials", "vert.hardware_paints_sanitary_tiles_plywood"],
    customer_types: ["cust.b2b_registered", "cust.b2c_consumer"],
    states: ["state.MH"],
    aato_inr: 3_00_00_000,
  });
  assert.equal(r.conflicts.length, 0);
  assert.ok(r.documents.includes("doc.tax_invoice"));
  assert.ok(!r.documents.includes("doc.e_invoice_irn"));
  assert.ok(r.charges.includes("chg.round_off"));
  assert.ok(r.taxes.includes("tax.gst.cgst"));
  assert.equal(r.state_overlays["state.MH"].gst_state_code, "27");
  assert.ok(r.validation_rules.includes("rule.tax.intra_inter"));
});

test("resolve: composition forbids tax lines and conflicts with exports", () => {
  const r = lib.resolveProfile({ gst_registration: ["gstreg.composition_goods"], roles: ["role.retailer"], verticals: ["vert.kirana_general_retail"], channels: ["chan.export"] });
  assert.ok(r.forbidden_charges.includes("chg.cgst"));
  assert.ok(!r.charges.includes("chg.cgst"));
  assert.ok(r.documents.includes("doc.bill_of_supply"));
  assert.ok(!r.documents.includes("doc.tax_invoice"));
  assert.ok(r.conflicts.some((c) => c.id === "rule.combo.composition_inter_state" && c.severity === "error"));
});

test("resolve: e-invoice above ₹5 cr and archetypes", () => {
  const r = lib.resolveProfile({ verticals: ["vert.steel_metals_scrap"], roles: ["role.distributor"], customer_types: ["cust.b2b_registered"], aato_inr: 20_00_00_000 });
  assert.ok(r.documents.includes("doc.e_invoice_irn"));
  const arch = lib.listArchetypes();
  assert.ok(arch.length >= 80);
  const a = lib.resolveArchetype("arch.punjab_arhatiya", { states: ["state.PB"] });
  assert.ok(a.taxes.includes("tax.state.mandi_fee"));
  assert.ok(a.state_overlays["state.PB"].apmc_mandi);
});

test("every vertical resolves without throwing", () => {
  for (const v of lib.listVerticals()) {
    const r = lib.resolveProfile({ verticals: [v], states: ["state.DL"] });
    assert.ok(r.charges.length > 10, v);
  }
});
