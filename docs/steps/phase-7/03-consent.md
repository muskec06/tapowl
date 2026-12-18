# Phase 7 / 03 — Consent (UMP) provider

**Goal:** No ad request happens before consent where it is required (PROJECT.md §8).

**Tasks**
- kit Consent gets a UMP provider (Android) next to the fake one; the web build keeps
  the fake provider (demos show no real ads).
- Flow: consent form at first launch when required; a "Privacy options" entry in
  settings re-opens it; Ads refuses requests until Consent says ready.
- Tests: kit unit tests with a scripted fake UMP (required / not required / error);
  the emulator smoke runs with the UMP debug geography set to "not EEA".
- i18n keys for the settings entry in EN and TR.

**Done when:** kit tests and android CI green; kit version bumped; pushed.

**Out of scope:** ad and billing providers (04, 05).
