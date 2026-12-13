# Phase 1 / 01 — Kit: flow and save

**Goal:** Every game gets the same scene flow and a versioned save file from the kit.

**Tasks**
- Kit layout: `kit/<module>/` folders, one autoload entry script per module; the scaffold
  registers kit autoloads in project.godot (tools/scaffold) and kit_sync keeps them.
- flow: boot → menu → level → result, plus pause; `Flow.goto(screen, params)` with a
  fade transition; screens are scenes a template provides by name.
- save: `Save.data` dictionary with `version`, migrations by version number, settings
  (sound, music, haptics, locale), progress (levels done, stars); atomic write to user://.
- Headless tests in kit/tests/ run by a new tool test (scaffold a blank game, run them).
- Bump kit/VERSION; blank template uses flow with menu and result screens.

**Done when:** kit tests and all tool tests green locally and in Actions; blank still
passes `verify.py --stage` gates for greybox; pushed.

**Out of scope:** visual theme, audio, ads, sort template.
