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

## Colour with a purpose

Assign each important category a stable, high-contrast colour and keep it consistent throughout one image. State the mapping in the prompt (for example: blue = cladding, amber = light path; red = oxidation/anode, blue = reduction/cathode). Select colours that remain distinguishable against the background and for colour-vision differences; pair colour with labels, shape, line style or symbols so colour is never the only cue. Use warm highlights for energy, flow or the active step only when that interpretation fits the topic. Avoid colouring everything equally brightly.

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
- **Finish:** polished 3D materials, controlled cinematic lighting, strong value contrast, crisp focus and readable callout styling.
- **Text:** exact short labels, requested language, and explicit instruction not to add other text; or blank callout areas for later typesetting.
- **Output:** orientation/aspect ratio and any accessibility needs.
- **Exclusions:** no extra parts, inaccurate arrows/equations, clutter, watermark, unrelated icons or decorative text.

Use the MCP tool `compose_visual_prompt` to format a prompt if connected. Use `render_visual` only when the user or agent has configured the optional image service; otherwise use the agent's available image-generation tool. Never claim an image was generated unless a render actually returned.

## Finish

Inspect the generated image for legibility, correct parts, relationships, colours and labels. If a meaningful error is present, revise and regenerate. Deliver the image in the requested format with a short title or caption; state uncertainty only when it affects use. Do not promise viral reach, exact 3D reconstruction or perfect text rendering.
