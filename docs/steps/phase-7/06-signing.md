# Phase 7 / 06 — Release signing

**Asks the user first:** the user creates the upload keystore (or lets CI generate it
once) and stores it and its passwords as GitHub Secrets; Play App Signing is enabled in
the console by the user.

**Goal:** A manual workflow builds a signed release AAB for the candidate.

**Tasks**
- .github/workflows/release.yml (workflow_dispatch, input: game id): slim release
  template, secrets for keystore, ad unit IDs and version code; uploads the AAB as an
  artifact (14 days); never runs on push.
- Version code and name from game.json; the workflow refuses a game not at stage
  release or with a version code already used.
- No keystore, password or ID ever reaches the repo or the logs (masked).

**Done when:** a dispatched run produces a signed AAB (verified with apksigner/bundletool
in the job); pushed.

**Done (2026-12-18):** release.yml + tools/release_check.py; export_android `--upload-key`
(check_signed). Verified with a `dry_run` dispatch (throwaway key, test IDs); the store
run waits for the user's keystore secrets and stage release.

**Out of scope:** uploading to Play (08).
