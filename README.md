# tapowl

A game factory: a pipeline that turns ideas into small, polished 2D mobile games with
Godot 4. Rules run headless so bots can play them, every game passes the same
verification gates, and finished games are published as playable web demos before any
store release.

Status: early. See [docs/STATUS.md](docs/STATUS.md).

## How it works

```
ideas/ → brief → greybox → content → polish → verified → web demo → (selected) release
```

- `games/<id>/` — one folder per game, with its own manifest and status
- `kit/` — shared Godot addon: flow, save, UI, feel, audio, monetization interfaces
- `templates/` — genre templates
- `tools/` — scaffold, registry, bots and gates
- `docs/` — project design, decisions, step-by-step plan

Design: [docs/PROJECT.md](docs/PROJECT.md).

## Games

Playable web demos (phone size works best): https://muskec06.github.io/tapowl/

| Game | Template | Stage | Demo |
| --- | --- | --- | --- |
| Tide Pools | sort | demo | [play](https://muskec06.github.io/tapowl/tide-pools/) |

## Development

```
python3 tools/progress.py
python3 -m unittest discover -s tools -q
```

## License

Code: AGPL-3.0-or-later, Copyright (C) 2026 Mustafa Keceli. Game names, art and audio
are not covered by that license. See [NOTICE.md](NOTICE.md).
