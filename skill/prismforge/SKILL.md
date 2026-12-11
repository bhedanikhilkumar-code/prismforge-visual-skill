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

When confirmed, turn the still into a short explainer video:
1. **Object motion:** one restrained camera move + part motion that matches the physics — slow push-in, gentle orbit/tilt, rotating rotor/blades, pulsing glow only on the active part, animated flow arrows (wind, electron, heat, data), cutaway cross-section reveal. No spin, bounce or cartoon jiggle.
2. **One-by-one explanation:** text highlights appear in sequence, 3–5 short points, ~2.5–3.5 s each, bottom-third caption style. Each point lights up its labelled part (ring/underline) exactly when its line appears. Keep the colour key from the still image.
3. **Pacing:** 12–20 s total, 16:9 for YouTube/Reels or 9:16 for Shorts. End on the output/endpoint (e.g. houses lit / grid connected) with the title card. No watermark, no extra text, no stock sparkles.
4. **Tooling:** if the agent has image-to-video, use `compose_animation_prompt` (MCP) to build the shot list + motion prompt, then render with the agent's video tool. If only still-image animation is available, build it deterministically: Ken Burns push-in + animated highlight boxes + timed captions over the approved still — same shot list, no new science.
5. **QA gate:** check object motion does not invent parts, text order matches physics flow (input → conversion → output), labels stay legible during motion. Fix and regenerate on failure.

## Finish

Inspect the generated image for legibility, correct parts, relationships, colours and labels. Check two realism gates before delivering: (1) does it look like industrial photography / a real machine, not a cartoon or glossy AI sticker? (2) is every output/delivery path a clean physical line to a believable endpoint — no blob-cable, no sparkles? If either gate fails, revise the prompt with the exclusion and regenerate. Deliver the image in the requested format with a short title or caption; state uncertainty only when it affects use. Do not promise viral reach, exact 3D reconstruction or perfect text rendering.
