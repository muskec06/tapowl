# Phase 1 / 05 — Kit: i18n

**Goal:** Runtime language switch and a stricter i18n gate.

**Tasks**
- i18n: locale from save or OS (fallback en), `I18n.set_locale()` updates open screens;
  plural helper; number formatting.
- Kit strings (buttons, popups) in kit/i18n/*.po merged with game .po files.
- i18n gate: also check placeholder parity (`%d`, `{name}`) between locales and
  flag labels whose text overflows at 390x844 (headless measure with the theme font).
- Settings screen in flow with a language toggle (EN/TR).

**Done when:** tests green; i18n gate catches a placeholder mismatch and an overflow
in tests; pushed.

**Out of scope:** more than EN and TR, right-to-left scripts.
