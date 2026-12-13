# Phase 1 / 03 — Kit: feel

**Goal:** Shared juice so every game feels responsive without per-game code.

**Tasks**
- feel: tween presets (pop, squash, slide-in, shake, bounce) as functions on nodes;
  hit-stop; screen shake with decay; all respect a "reduce motion" setting.
- Particles: 3 presets (sparkle, burst, confetti) built in code with GPUParticles2D/
  CPUParticles2D that work in the Compatibility renderer and on web.
- Haptics: `Feel.haptic(light|medium|heavy)` → `Input.vibrate_handheld`, off on desktop/web,
  setting from save.
- Demo scene in kit/ to preview presets; headless test checks presets run without errors.

**Done when:** tests green; preview scene screenshot shows particles; pushed.

**Out of scope:** audio, game-specific effects.
