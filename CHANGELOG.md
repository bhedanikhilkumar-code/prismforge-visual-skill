# Changelog

## 1.0.9 — 2026-12-12

- Realistic + logical images fix: prompts now require a written left-to-right causal logic chain (source -> conversion -> storage/transport -> endpoint) with real PBR materials/supports and one continuous path; Blender-photoreal finish (tempered glass, anodised aluminium, silicon cells, daylight/sky HDRI, muted natural background).
- Baked-in image text is forbidden: image models garble words (e.g. "Photovoltic"), so no words/letters/labels are rendered in-image; labels are added afterwards as verified post-render overlays.
- Render QA checklist added (spelling, logic, realism, output paths) with a regenerate-once rule; MCP prompt builder and helpers (`build_logic_chain`, `qa_checklist`) enforce the same gates.

## 1.0.8 — 2026-12-12

- Removed the image-to-video / explainer-video function completely: `animate_visual`, `compose_animation_prompt` and the `prismforge_mcp/animate.py` renderer (zoom/camera, motion overlays, caption-sync, 3D sway/parallax, highlight ring) are gone, along with their tests. The MCP server now exposes photo tools only (`compose_visual_prompt`, `render_visual`).
- SKILL.md and README no longer describe video generation; PrismForge is photo-only from v1.0.8. The 6-image gallery, realism rules and photo workflow are unchanged.

## 1.0.7 — 2026-12-12

- Rotation removed everywhere: the still image never turns/tilts/warps/blurs. `rotor_spin` motion is rejected; Rotor Blades now use a glow sweep + hub sway (translation only).
- 3D viewing added: slow push-in onto the part being explained + gentle few-px side sway + depth-layer overlays (wind/dots/sweep move at a different speed) + drop-shadow highlight ring.
- Zoom lands on the part: each scene zooms so the target is fully visible, centred and clear of the caption bar (up to 2.2x, was 1.06x).
- Caption sync locked harder: exactly one caption at a time, it names exactly the zoomed part and starts with its exact label; next text only when its scene starts. Frame-by-frame QA gate made mandatory in SKILL.md.


## 1.0.6 — 2026-12-12

- Motion/coordinate bug fixes from the v3 demo QA (keeps the v1.0.5 caption-text sync: only the current step's caption shows, next text only when its step starts, caption starts with its exact label).
- Hub disc: corrected y-scaling (y by height, not width), so the rotor_spin disc rotates on the hub instead of as a circular cut on the blade/sky edge.
- Wind streaks now stay inside the highlighted wind area; they no longer fly across the nacelle/gearbox/generator.
- Electricity dots now run along the measured overhead power lines to the poles; no more floating horizontal dot-line over sky and labels. Bboxes for Gearbox/Generator/Rotor/Electricity retuned to the measured parts in the 16:9 base.
- Highlight is clipped to the frame after the zoom transform and the push-in is gentler (6%), so the ring is never truncated and no black bars appear at edges. Regression tests added for hub scaling, wind containment, power-line path, frame clipping and bbox tuning.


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
