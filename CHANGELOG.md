# Changelog

## 1.0.5 — 2026-12-11

- Caption-text sync fix: each scene has an exact label, caption must start with it, only the current scene caption shows only during that scene, next point text appears only at its own scene. Ring/spotlight/motion now use zoom-transformed bbox coords so highlight, moving part and text stay on the same part.
- Wind Turbine demo rebuilt as v3 with 5 synced steps.

## 1.0.4 — 2026-12-11

- Fix animation: real object-motion renderer (`animate_visual`) with rotor_spin/wind/electricity/pulse, spotlight dim + pulsing ring, bottom-third captions. Ken-Burns/zoom-only forbidden.
- Demo rule locked: always deliver approved still image full quality together with the animation, never video alone.
- SKILL.md and MCP `compose_animation_prompt` updated to mandate the renderer.

## 1.0.3 — 2026-12-11

- README gallery: 6 real renders at the start (Ruby Laser, Optical Fibre, H2 Fuel Cell, Lead-Acid Battery, Melt Spinning, Wind Turbine).
- Opt-in animation: image → explainer video plan (object motion + one-by-one text highlights) in SKILL.md and MCP `compose_animation_prompt`.

## 1.0.2 — 2026-12-11

- Realism guardrail: photo-real materials, no cartoon/clay/AI look; electricity/output must be drawn as neat physical lines to a believable endpoint, no blob-cable/sparkles.

## 1.0.1 — 2026-12-11

- Exclude generated Python package metadata from the repository; refresh the standalone skill ZIP.

## 1.0.0 — 2026-12-11

- First public release of the PrismForge portable visual skill.
- Add optional local stdio MCP server for prompt composition and OpenAI-compatible image rendering.
- Add installer helper, user documentation, developer contribution guide and tests.
