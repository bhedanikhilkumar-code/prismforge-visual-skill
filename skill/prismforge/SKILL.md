---
name: prismforge
description: Creates vivid, colour-coded 3D visuals and educational infographics that make a topic, process or logic easier to understand. Use when the user asks for a 3D explainer, a colourful concept image, a labelled technical visual or key-point highlights.
---

# PrismForge — vivid visuals that explain

Use this skill to turn a topic into a striking visual without sacrificing what is true. The person may provide only a topic or may provide source material. Make the useful visual with the image-generation capability available in this agent; when the PrismForge MCP server is connected, use its tools where helpful.

## Start with the idea

1. Identify the single main idea the image should teach. Extract the essential parts, relationships, sequence, direction and key facts from the user's supplied material. For technical or factual subjects, check the source before composing; do not fill gaps with guesses.
2. Choose the image type that best explains it: a cinematic 3D cutaway, labelled mechanism, before/after, process sequence, component exploded view or a simple 3D concept illustration. Do not force every topic into a poster full of panels.
3. Reuse the user's requested subject, language, audience, aspect ratio and visual style. If something minor is missing, make a reasonable labelled assumption and proceed. Ask only when a missing choice would change the meaning or make the visual unusable.
4. Give the composition a clear visual hierarchy: one focal subject; supporting components; a small number of high-contrast callouts for the main points; generous breathing room. Prefer a dramatic but legible studio-lit 3D render, rich colour grading, crisp materials and controlled glow over clutter or random neon.

## Logic chain first — mandatory (v1.0.9)

Before any render, write the image's causal chain in one line, left to right: **energy/material source → conversion → storage/transport → output/endpoint**. Every visible element must sit on this chain; if an element cannot be placed on it, remove it.

- State each step's physical material and support: e.g. "sunlight → silicon photovoltaic cells in a tempered-glass + anodised-aluminium framed panel bolted to a steel ground mount → DC cable along the mount → wall-mounted inverter on a concrete pad → battery on a concrete pad → thin overhead lines to the house". No floating boxes, no objects sitting in grass, no invented cross-section layers.
- One continuous path only: current/energy/light must travel through ONE unbroken route from source to endpoint. No branches that go nowhere, no arrows that start or end in mid-air.
- Order matters: elements appear in causal order left-to-right (or top-to-bottom for vertical flows). A viewer who cannot trace source → output in 5 seconds means the prompt is wrong — rewrite it before rendering.
- If the physics of a step is cutaway/internal, show it as a clean single cut plane on the real object (not a random exploded stack of layers), and keep the object otherwise whole and mounted.

## Realism first — never AI-looking

- Demand photo realism in every render: realistic physical materials (brushed metal, copper, glass, painted steel, concrete, fabric), real-world seams, bolts and surface imperfection, physically plausible lighting and shadows, natural colour grading at golden-hour / studio light.
- Explicitly exclude the cheap AI look: no cartoon sticker art, no glossy plastic toy look, no flat generic 3D clay render, no over-saturated neon glow, no fake sparkles/lightning/bokeh clutter.
- Blender-photoreal materials (v1.0.9): specify real PBR materials by name — e.g. tempered glass, anodised aluminium frame, silicon solar cells, brushed steel, copper wire, concrete pads. Lighting: soft daylight / sky HDRI with natural shadows, not studio neon. Background: muted realistic scenery (real sky, ground, foliage) in natural colours — no fantasy glow, no dark void with sparkles. If it reads as a glossy plastic toy render, the prompt failed: name the exact real materials and regenerate.
- Use colour coding with richness, not flatness. High colour grading means cinematic teal-orange grade, vivid but believable. If it looks like a cartoon icon pack instead of industrial engineering photography, regenerate.

## Colour with a purpose

Assign each important category a stable, high-contrast colour and keep it consistent throughout one image. State the mapping in the prompt (for example: blue = cladding, amber = light path; red = oxidation/anode, blue = reduction/cathode). Select colours that remain distinguishable against the background and for colour-vision differences; pair colour with labels, shape, line style or symbols so colour is never the only cue. Use warm highlights for energy, flow or the active step only when that interpretation fits the topic. Avoid colouring everything equally brightly.

## Outputs and delivery paths must be drawn cleanly

- Any output, flow or delivery — electricity output, energy to grid, heat, water, data, product — must be drawn as neat real-world infrastructure: thin overhead power lines on poles to houses/substation, pipes, channels, ducts, handover marks. One clean reading path from source to endpoint.
- NEVER draw a messy glowing green cartoon cable blob, scribbled laser line, sparkle shower or lightning explosion to represent output/energy. That is the #1 realism failure. If nothing physical exists for the output, show a short clean arrow to a clearly labelled endpoint object (houses, grid pylon, lamp, factory) with thin minimal lines — not glitter.
- Wind (or any invisible flow) is only a soft translucent blue ribbon/arrow field behind the subject. Output paths are thin dark/thin realistic lines, kept apart from flow arrows. Labels must sit next to the physical thing they name.

## Protect meaning and readability

- Keep the science, engineering, mathematics, logic, anatomy and direction of flow correct. Preserve equations and units exactly when supplied. Do not invent a mechanism, label, numerical value or result to make the art look more convincing.
- Prefer a concise title and only the labels that help a viewer understand the focal mechanism. Match the language requested by the user. Do not add a wall of text, fake lettering, watermark, logo or invented branding.
- Baked-in image text is FORBIDDEN (v1.0.9). Image models garble words (e.g. "Photovoltic" for "Photovoltaic"). Never ask the image model to draw any word, letter or label inside the image; the prompt must say: no text, no letters, no labels — leave clean empty space where overlay labels will go. After rendering, add labels as a post-render overlay (Pillow/SVG/typesetting tools) with verified spelling, pointer lines to the correct part, and a dark translucent chip behind each label for legibility. If a deliverable must be model-only, the labels list goes in the caption text instead — never baked in. QA rule: any image containing model-drawn words fails automatically; regenerate with NO text.
- Keep callout pointers attached to the correct part. Use arrows only when their direction has a real meaning. Distinguish electron, ion, energy, information and material flows rather than using one ambiguous arrow style.
- Keep callout pointers attached to the correct part. Use arrows only when their direction has a real meaning. Distinguish electron, ion, energy, information and material flows rather than using one ambiguous arrow style.
- Treat generated visuals as illustrations, not evidence. If a source conflict or uncertainty changes the meaning, preserve it in the caption or ask for the missing detail.

## Prompt recipe

Build a self-contained prompt that specifies:

- **Subject and purpose:** the exact topic and what the viewer should learn.
- **Factual anchors:** only source-supported parts and how they relate.
- **Composition:** central object/view, camera angle, cutaway or sequence, background and empty space for labels.
- **Colour key:** each colour and the category it means.
- **Finish:** photorealistic 3D materials (metal, glass, copper where relevant), credible cinematic lighting, strong value contrast, crisp focus and readable callout styling. Name exclusions explicitly: NOT cartoon, NOT clay render, NOT glossy AI plastic; NO sparkles, NO lightning, NO messy glowing cable.
- **Output/delivery geometry:** for any energy/material/data output, state the exact neat physical form — e.g. "electricity output as thin overhead power lines on wooden poles running to 2–3 small houses at bottom-right, clean and minimal" — and what NOT to draw.
- **Logic chain:** the one-line left-to-right causal chain with materials and supports (see above) — the prompt must contain it verbatim and the render must show exactly that order.
- **Text/labels:** NO baked-in text. Say "no text, no letters, no words anywhere in the image; leave clean empty space for post-render overlay labels". List the overlay labels (verified spelling) separately for the typesetting step; never ask the model to render them. Requested label language goes in the overlay spec, not the image prompt.
- **Finish (Blender-photoreal):** name real PBR materials, soft daylight/sky HDRI lighting, muted realistic background; exclusions: no glossy plastic toy look, no glowing blobs/sparkles, no fantasy glow.
- **Output:** orientation/aspect ratio and any accessibility needs.
- **Exclusions:** no extra parts, inaccurate arrows/equations, clutter, watermark, unrelated icons or decorative text.

Use the MCP tool `compose_visual_prompt` to format a prompt if connected. Use `render_visual` only when the user or agent has configured the optional image service; otherwise use the agent's available image-generation tool. Never claim an image was generated unless a render actually returned.

## Photo only — no video (v1.0.8)

Video generation was removed in v1.0.8. This skill makes still images only: do not offer, plan or render explainer videos, animations, image-to-video conversions or motion effects. If a user asks for a video, make the still image instead and say that PrismForge is photo-only.

## Finish

Render QA checklist (v1.0.9) — every image must pass all four before delivery:
1. **Spelling/text:** zero model-drawn words; overlay labels spell-checked word by word; pointer lines hit the named part.
2. **Logic:** the render follows the written causal chain in order; every object sits on a plausible support/surface; energy/current follows one continuous path from source to endpoint.
3. **Realism:** PBR materials read as the named real materials (glass/metal/silicon/concrete), soft daylight/sky lighting, muted natural background; no plastic toy look, no glowing blobs, no sparkles, no fantasy glow.
4. **Output paths:** every output is a clean physical line to a believable endpoint — no blob-cable, no sparkles.

**Regenerate-once rule:** if any check fails, tighten the prompt (name the exact failure, add the exclusion or fix the chain step) and regenerate exactly once. If the second render still fails, deliver the better one with the failure stated plainly — never loop silently. Deliver the image in the requested format with a short title or caption; state uncertainty only when it affects use. Do not promise viral reach, exact 3D reconstruction or perfect text rendering.
