# Phase 7 / 08a3 — Age question for ads (no account needed)

**Goal:** Players under 18 get no personalized ads and no consent form (D-066, D-067).

**Tasks**
- Kit screen `age`, shown once at the first start of builds with real ads, before consent.
- Under-age tag in UMP and in the Mobile Ads request configuration; PG rating for all.
- The emulator smoke test plays as an adult, then starts once as a player under 18 (EEA).
- Propose the privacy policy sentence; the user approves the wording before it is published.

**Done when:** kit tests and the emulator cover both answers; CI green; pushed.

**Out of scope:** any console action (08b); changing the answer later in settings.
