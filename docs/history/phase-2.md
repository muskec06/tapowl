# Phase 2 — older handoff notes

### 01-brief-rubric — done (eda590c)
- Has: tools/scaffold/design/brief.md (7 sections), docs/rubric.md (6 criteria, pass 22/30,
  min 3), tools/review.py (record, check, brief_hash), verify gate `brief` (brief stage),
  tools/stage.py (advance: stage gates recorded, next stage, game STATUS row, REGISTRY)
- Next step uses: newgame → write brief → reviewer subagent with rubric + brief only →
  `review.py <id> record '<json>'` → `stage.py <id> advance`
- Run: python3 tools/stage.py <id> advance
- Decision: D-029

### 05-feel-checklist — done (e131078)
- Has: docs/feel-checklist.md, tools/feel.py (shots → build/logs/feel/*.png + events.md,
  record, check, project_hash), gate `feel` in polish+; sort web_plan adds a menu shot
- Fixes found by the review: sort level pointer missed level start (now re-placed per
  frame), kit TapButton press tween ignored reduce motion (kit 0.9.1)
- Next step uses: feel.py tide-pools shots → reviewer agent (checklist + shots + events.md
  only) → feel.py tide-pools record '<json>'; tide-pools must take both fixes (kit_sync, level.gd)
- Decision: D-030; reviewer also gets events.md (sound/haptics cannot show in screenshots)
