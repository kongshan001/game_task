# Source / provenance

- Upstream: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- Pinned commit: `4a1a306d4edd3b7668012d3f5a2849246ed5be10`
- Commit date: 2026-12-20 (upstream `main`; API `commits[0]` 2026-12-20T09:30:58Z)
- Upstream release: **v3.0.1** (2026-12-14; v3.0.0 "Game Loop" 2026-12-14; v2.0.0 2026-11-11)
- Vendored: 2026-12-20 (previous pin `c6ca6c41c839b68319ffc08430b99ab768debc32`, 79 skills, 2026-11-29)
- License: Apache License 2.0 (see `LICENSE`); attribution notice in `NOTICE`
- Upstream baseline: Godot 4.8 stable, three.js r187, Unity 6.7 LTS (6.3 LTS supported), Unreal 5.9,
  Phaser 4.3, PixiJS 8.23, Bevy 0.20, Ebitengine v2.10.7 (see `docs/VERSION-SUPPORT.md`, verified 2026-12-16)

## What changed since the previous pin (79 → 82 skills)

- **New skills (3):**
  - `skills/workflows/game-loop/` — Game Loop: idea → playable build → playtest → improve passes
    (effort presets Quick Play / Arcade / Overdrive / Insane / Ultra; optional journal + single-file
    snapshots in `scripts/game_loop.py`, Python 3.10+).
  - `skills/disciplines/game-visuals/` — plain-language art direction → lighting / material /
    particle / renderer choices (references: `looks.md`, `renderers.md`).
  - `skills/web-engines/web-game-playtest/` — browser playtest via real inputs + screenshots/report
    (`scripts/playtest.mjs`, Node 22+ + Playwright; `--file` offline HTML or loopback URL).
- **Router rewritten** (`router/SKILL.md`): shorter intent-first router with an "All skills" name
  list; updated `router/references/routing-table.md` and `engine-detection.md`.
- **All active skills refreshed** for the 4.8 / r187 / 5.9 etc. baselines and v3.0 fixes; new
  `skills/disciplines/performance-optimization/assets/frame_stats.gd`; game-feel, game-ui-ux,
  platformer, create-game-assets, godot-*, threejs-* text updated (see `docs/workflows/game-dev-skill-router.md`).
- **Docs/evals:** `docs/VERSION-SUPPORT.md` (2026-12-16), `evals/GAME-LOOP.md` (routing review: 410
  requests, precision 96.85%, recall 99.21%), `evals/README.md`, `evals/RESULTS.md` updated.

## What was copied

`LICENSE`, `NOTICE`, `README.md`, `router/` (1 SKILL.md + `references/` + `agents/openai.yaml`),
`skills/` (all **82** SKILL.md + their `references/`, `scripts/`, `assets/`, `agents/`), four docs
(`VERSION-SUPPORT.md`, `COMPATIBILITY.md`, `INSTALLATION.md`, `SKILL-FORMAT.md`), and the three eval
files (`evals/RESULTS.md`, `evals/README.md`, `evals/GAME-LOOP.md`).

## What was intentionally excluded

- `.git/` history, `.gitignore`
- `docs/assets/` (5.4 MB of site/banner images)
- top-level `scripts/` (site generator / validator / eval runner / `game-starter` plugin) and `tests/`
- `templates/`, `.github/`, `.claude-plugin/`, `CHANGELOG.md`, `CONTRIBUTING.md`,
  `evals/triggers.json` (120 KB prompt corpus)

## Audit note

The vendored text was reviewed for install/host-mutating instructions. No skill in the
**project-activated subset** forces a network call, secret collection, `sudo`, or a third-party
installer.

- `game-loop/scripts/game_loop.py` — local journal + single-file snapshot helper; stdlib only,
  no network/model/subprocess calls; never overwrites game files (new files only; SHA-256 checks).
- `web-game-playtest/scripts/playtest.mjs` — Playwright runner; accepts only a local `--file` HTML
  or an `http(s)` **loopback** URL without credentials; writes `plan.json`/`report.json`/PNGs/WebM
  to a **new** output dir. Needs Node 22+ with `playwright`/`@playwright/test` installed; not
  installed or auto-run by this project.
- `game-visuals/` — text + references only (no scripts).
- `create-game-assets` mentions optional raster QA helpers (`scripts/asset_report.py`,
  `scripts/build_preview_sheet.py`; now PEP 723 / `uv run` or a venv); this project does **not**
  run them.
- Upstream skills for other engines (Unity/Unreal/Roblox/Ebitengine/pygame/LÖVE/PixiJS) and
  publishing workflows contain vendor-specific CLI/CI instructions; they stay vendor-only and are
  not activated.

## Local modifications

The upstream tree is otherwise unmodified. Project activation copies live in
`.claude/skills/` and add an attribution comment after the frontmatter; the `router` skill was
renamed `gamedev-router` and gained a project activation/version section + project quick routing
card; project notes were added to version-sensitive active skills. See `.claude/skills/NOTICE`,
`.claude/skills/ACTIVATION-NOTES.md` and `docs/workflows/game-dev-skill-router.md`.
