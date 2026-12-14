# Phase 2 — older handoff notes

### 01-brief-rubric — done (eda590c)
- Has: tools/scaffold/design/brief.md (7 sections), docs/rubric.md (6 criteria, pass 22/30,
  min 3), tools/review.py (record, check, brief_hash), verify gate `brief` (brief stage),
  tools/stage.py (advance: stage gates recorded, next stage, game STATUS row, REGISTRY)
- Next step uses: newgame → write brief → reviewer subagent with rubric + brief only →
  `review.py <id> record '<json>'` → `stage.py <id> advance`
- Run: python3 tools/stage.py <id> advance
- Decision: D-029
