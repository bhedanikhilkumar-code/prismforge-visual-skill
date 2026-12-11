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

## Realism first — never AI-looking

- Demand photo realism in every render: realistic physical materials (brushed metal, copper, glass, painted steel, concrete, fabric), real-world seams, bolts and surface imperfection, physically plausible lighting and shadows, natural colour grading at golden-hour / studio light.
- Explicitly exclude the cheap AI look: no cartoon sticker art, no glossy plastic toy look, no flat generic 3D clay render, no over-saturated neon glow, no fake sparkles/lightning/bokeh clutter.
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
- Image generators may misspell labels or draw incorrect small text. For exact technical wording, ask the image tool to leave clean empty callout panels or use short labels only. Inspect the result; if text is wrong, create a clean version and have the agent typeset verified labels with its available layout/image tools. Do not present misspelled text as correct.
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
- **Text:** exact short labels, requested language, and explicit instruction not to add other text; or blank callout areas for later typesetting.
- **Output:** orientation/aspect ratio and any accessibility needs.
- **Exclusions:** no extra parts, inaccurate arrows/equations, clutter, watermark, unrelated icons or decorative text.

Use the MCP tool `compose_visual_prompt` to format a prompt if connected. Use `render_visual` only when the user or agent has configured the optional image service; otherwise use the agent's available image-generation tool. Never claim an image was generated unless a render actually returned.

## From still image to explainer video (opt-in)

Do NOT auto-animate. Finish the still image first, show it, and only animate after the user says yes (e.g. "is image ko video me convert karo").

DEMO RULE (locked): every demo / final delivery shows the approved still image FULL QUALITY together with the animation — never video alone. Always attach both: original still + rendered video.

When confirmed, turn the still into a short explainer video with the deterministic renderer — NOT a zoom-only slideshow:

1. **NO ROTATION (locked, v1.0.7):** the still image must NEVER turn, tilt, warp or blur. No crop turning, no hub-disc turning, no perspective warp. The image stays upright and in its original orientation for the whole video. Any motion that turns the picture is a failed render — delete it and re-render.

2. **3D viewing (locked, v1.0.7):** the viewer must feel depth without the picture turning: a slow push-in onto the part being explained, a gentle side sway of a few pixels, and a depth-layer effect where overlays (wind arrows, electricity dots, glow sweep) travel at a different speed from the camera. The highlight ring carries a drop shadow so the part pops out of the background. This push + sway + layered motion is the 3D viewing; turning the image is not.

3. **Zoom lands on the part being explained (locked):** each scene zooms so its target is FULLY visible, centred, with margin, and clear of the bottom caption bar. At the end of the push the part fills the frame and is easy to read — not a tiny corner of a wide shot, not clipped at an edge.

4. **Caption = exactly what is in view (locked):** exactly ONE caption on screen at a time. The text names the exact part the zoom is on and nothing else. The next text appears ONLY when its own scene starts — never early, never two together, never a leftover from the last scene. Every caption starts with its exact label (e.g. "Gearbox — ..."), and the ring, spotlight and motion sit on that same part at its zoomed position. If the text says Gearbox, the view must be on the Gearbox.

5. **Mandatory layered motion every scene:** at least one of wind arrows / electricity dots along the real physical lines / glow sweep across the part / pulse ring — travelling at a different speed from the camera (parallax). Ken-Burns-only or a static zoomed still is FORBIDDEN and counts as a failed render. Motion overlays stay INSIDE the highlighted area and ON the actual power lines / part in the image — never floating over sky, labels or other parts.

6. **One-by-one explanation:** 3–8 scenes, ~3–4 s each, bottom-third caption bar with step dots + progress bar. Order follows real flow: input → conversion → output endpoint.

7. **Tooling:** call MCP `animate_visual` with `scenes_json` (label + caption + bbox 0–1000 + motion + hub). It renders 1920×1080 30fps via Pillow+ffmpeg. If MCP is unavailable, run the same `prismforge_mcp/animate.py` directly — do NOT fall back to zoompan + static top captions.

8. **QA gate (frame-by-frame, mandatory):** extract a frame from the middle of EVERY scene and check: (a) image upright, zero turning/tilt; (b) zoomed part fully visible, centred, not clipped; (c) caption names exactly that part and no other caption text shows; (d) ring on the correct part; (e) layered motion visible (arrows/dots/sweep/pulse + sway); (f) no black corners, no invented parts. Fix and re-render on any failure. Never deliver a video that has not passed this gate.

9. **Pacing:** 12–20 s total, 16:9. End on the output endpoint (houses lit / grid). No watermark, no sparkles.

## Finish


Inspect the generated image for legibility, correct parts, relationships, colours and labels. Check two realism gates before delivering: (1) does it look like industrial photography / a real machine, not a cartoon or glossy AI sticker? (2) is every output/delivery path a clean physical line to a believable endpoint — no blob-cable, no sparkles? If either gate fails, revise the prompt with the exclusion and regenerate. Deliver the image in the requested format with a short title or caption; state uncertainty only when it affects use. Do not promise viral reach, exact 3D reconstruction or perfect text rendering.
