# Changelog

## Unreleased

- `splitGst` computes CGST and SGST/UTGST at half the rate and rounds each once. It used to round the full tax
  first and then halve it, which could be one paisa too high per tax.
- `splitGst` and `backCalculate` round exact half-paisa amounts up reliably, and treat negative amounts (credit
  notes) the same way as positive ones.
- `isValidGstRate`, `validGstRates` and `compensationCessAllowed` compare Indian calendar dates. They used the UTC
  date, so a local midnight in India, or a string such as `"22 Sep 2025"`, counted as the day before.

## 1.0.0

First release.

- Data: GST 2.0 and income-tax (2025 Act) rules, 55 industry files, 36 states/UTs, 92 document types, 119 units,
  85 cross-industry charges, regional lexicon in 14 languages, HSN/SAC → industry map, combination engine with
  86 archetypes.
- API: `detect`, `resolveProfile`, `resolveArchetype`, alias and id lookups, GSTIN parsing with checksum,
  HSN mapping, state lookups by code/GSTIN/PIN, GST split and date-aware rate checks, apparel ₹2,500 rule.
- ESM + CommonJS builds with TypeScript types; no runtime dependencies.
- Licensed AGPL-3.0-or-later.
