# Changelog

All notable changes to this project will be documented in this file. The
format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] — 2026-05-05

### Added

- Initial release with seven Presidio `PatternRecognizer` subclasses for
  Russian PII:
  - `InnRecognizer` (`INN_RU`) — 10 / 12 digit Russian taxpayer IDs with
    per-length checksum.
  - `SnilsRecognizer` (`SNILS`) — Russian Pension Fund insurance number
    with the official mod-101 checksum (including early-issue and
    overflow edge cases).
  - `OgrnRecognizer` (`OGRN`) — 13-digit primary state registration
    number for legal entities.
  - `OgrnipRecognizer` (`OGRNIP`) — 15-digit primary state registration
    number for sole proprietors.
  - `PassportRfRecognizer` (`PASSPORT_RF`) — Russian internal passport,
    4 + 6 digits (no checksum exists in the spec).
  - `PhoneRfRecognizer` (`PHONE_RF`) — `+7` / `8` phone numbers with
    arbitrary separators, validated to exactly 11 digits.
  - `BankAccountRfRecognizer` (`BANK_ACCOUNT_RF`) — 20-digit Russian
    legal-entity bank account (regex-only; full BIC-dependent checksum
    deferred to a future release).
- `register_all_ru_recognizers(registry)` helper for one-line wiring.
- `get_all_ru_recognizers()` for callers who want to filter the set.
- Pure-stdlib checksum primitives exposed at the top level: `inn10`,
  `inn12`, `snils`, `ogrn`, `ogrnip`, `luhn`.
- 61 tests covering every checksum branch and every Presidio integration
  path, run against `presidio-analyzer >= 2.2` on Python 3.10–3.13.
