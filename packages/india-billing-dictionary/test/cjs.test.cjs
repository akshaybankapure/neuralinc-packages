const assert = require("node:assert/strict");
const { test } = require("node:test");
const lib = require("../dist/index.cjs");

test("CommonJS build loads data and works", () => {
  assert.equal(lib.listVerticals().length, 55);
  assert.equal(lib.getState("33").id, "state.TN");
  assert.equal(lib.isValidGstin("29AAACB1234C1ZB"), true);
  assert.ok(lib.getDataDir().endsWith("billing-enrichment-dictionary") || lib.getDataDir().length > 0);
});
