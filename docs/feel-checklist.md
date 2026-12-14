# Feel checklist

Reviewed at the polish stage by a fresh agent that sees only this checklist, the
screenshots from `tools/feel.py <id> shots` and the list of feel/audio calls it writes
(build/logs/feel/events.md). Each item is answered yes/no with a short note.
`required` items must all be yes for the `feel` gate; the review is tied to a hash of
project/, so any later change to the game needs a new review.

| id | required | evidence | item |
| --- | --- | --- | --- |
| press_feedback | yes | events | Every control reacts when pressed (sound, haptic or motion) |
| move_motion | yes | events | A move animates the items it changes (pop, slide or lift) |
| completion_burst | yes | events | Finishing a part of the goal (a full container) shows a burst |
| win_celebration | yes | events, screenshots | A win shows a celebration and a clear result screen |
| fail_feedback | yes | events | A wrong action gets gentle feedback (shake or muted sound), never silence |
| sound_events | yes | events | Tap, move, win and fail each have a sound |
| haptics | no | events | Key events have light haptics |
| reduce_motion | yes | events | Shakes and bounces go through kit Feel calls that honor reduce motion |
| glanceable | yes | screenshots | The level state is readable at a glance on a 390x844 screenshot |
| shape_coding | yes | screenshots | Item kinds differ by shape as well as color |
| palette | yes | screenshots | Menu, level and result share one palette and look like one game |
| clear_next | yes | screenshots | Every screen makes the next action obvious |
| idle_life | no | events, screenshots | Something moves on screen while the player waits |

Answer format (JSON only):
`{"items": {"<id>": {"ok": true|false, "note": "<one sentence>"}, ...}}`
