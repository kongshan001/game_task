# Project-active game development skills

Source: `gamedev-skills/awesome-gamedev-agent-skills` @ `4a1a306d4edd3b7668012d3f5a2849246ed5be10`
(v3.0.1, 2026-12-14; refreshed 2026-12-20 from `c6ca6c41c839b68319ffc08430b99ab768debc32` / v2.0.0)
(Apache-2.0; see `NOTICE` and `LICENSE-Apache-2.0`). Vendor tree:
`third_party/awesome-gamedev-agent-skills/` (82 skills + router).

Active (27): `gamedev-router`, 7 Godot, 3 three.js, 1 web playtest, 9 disciplines, 3 genres,
3 workflows. Everything else in the vendor tree is **inactive** and must not be loaded unless a
task explicitly activates it. Start game-dev work with `gamedev-router`, then read 2-3 chosen
`SKILL.md` files. Do not load the whole catalog.

## Active list

| Group | Skills |
|---|---|
| Router (1) | `gamedev-router` (project copy of upstream `router`) |
| Godot 4.6 (7) | `godot-gdscript`, `godot-nodes-scenes`, `godot-2d-movement`, `godot-3d-essentials`, `godot-shaders`, `godot-ui-control`, `godot-gdscript-headless-testing` |
| three.js (3) | `threejs-scene-setup`, `threejs-gltf-loading`, `threejs-materials-lighting` |
| Web playtest (1) | `web-game-playtest` *(new in v3.0)* |
| Disciplines (9) | `create-game-assets`, `game-visuals` *(new in v3.0)*, `game-feel`, `game-ui-ux`, `performance-optimization`, `shader-programming`, `camera-systems`, `save-systems`, `input-systems` |
| Genres (3) | `platformer`, `tower-defense`, `roguelike` |
| Workflows (3) | `game-loop` *(new in v3.0)*, `prototype-fast`, `game-docs` |

## Changed in the 2026-12-20 refresh (v2.0.0 → v3.0.1)

- **New (3):** `game-loop` (workflows; idea → playable → playtest passes; Quick Play 3 / Arcade 8 /
  Overdrive 16 / Insane 32 / Ultra; `scripts/game_loop.py` journal helper), `game-visuals`
  (disciplines; lighting/material/effect choices from plain words), `web-game-playtest`
  (web-engines; Playwright replay via `scripts/playtest.mjs`).
- **Refreshed (23):** all previously active vendor skills were re-copied from the new vendor tree
  (Godot 4.8 / three.js r187 / Unreal 5.9 baselines upstream; v3.0 fixes in game-feel, game-ui-ux,
  performance-optimization, create-game-assets, platformer, godot-*, threejs-*). Project notes were
  re-applied with the Godot **4.6** / three.js **r180** version gate.
- **Router rewritten:** `gamedev-router/SKILL.md` now wraps the upstream v3.0.1 router (intent-first
  + "All skills" name list) with the project activation gate, version gate, GTL-vs-game-loop note and
  quick routing card; `references/` refreshed from upstream.
- **Not activated:** Unity/Unreal/Roblox/Ebitengine/Bevy/Phaser/PixiJS/Defold/LÖVE/pygame skills,
  inactive Godot skills (animation/audio/physics/tilemap/resources/multiplayer/export/csharp/signals-groups),
  inactive disciplines (game-ai, procedural-gen, level-design, dialogue-systems, audio-design,
  physics-tuning, ai-behavior-trees-utility-ai), inactive genres, `game-jam`/`steam-publish`/`itch-publish`.

Version gate: upstream baseline Godot 4.8 / three.js r187 / Unreal 5.9; this repo is Godot 4.6 and
three.js r180. See `docs/workflows/game-dev-skill-router.md`.
