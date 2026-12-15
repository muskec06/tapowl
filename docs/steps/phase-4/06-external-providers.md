# Phase 4 / 06 — External providers (user decision)

**Goal:** The user decides whether and which external asset services the factory uses.

**Tasks**
- Write a short options note (docs/notes/asset-providers.md): generated art, SFX and
  music services or MCP servers, cost model, license terms of their output, key handling.
- Stop and ask the user (CLAUDE.md: cost, license, external account). Without an answer,
  mark the step "waiting on user" and go on with 07 using the offline providers.
- If the user chooses one: one provider module behind the 02 interface, key in GitHub
  Secrets / environment, output license recorded; a test with a recorded fake response.

**Done when:** the user's decision is recorded in DECISIONS.md (and the provider works if
one was chosen); pushed.

**Out of scope:** paying for or signing up to a service on the user's behalf.
