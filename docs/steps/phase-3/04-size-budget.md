# Phase 3 / 04 — Size measurement

**Goal:** Every build reports its size, and the numbers are visible per game.

**Tasks**
- tools/size.py `<id>`: web (wasm, pck, total, gzip estimate), APK, AAB download size per
  ABI from bundletool; breakdown of the pack (largest files) and of the engine binary.
- Record the latest numbers in game.json (`size` block) from the Android and web jobs, or
  in the job summary when the job cannot push (decide and note in DECISIONS).
- Propose budgets (web download, Android download) from the measured baseline; the size
  gate reports them as warnings until 06 enforces them.

**Done when:** sizes for tide-pools appear in the job summary and the game STATUS; pushed.

**Out of scope:** making builds smaller (05, 06).
