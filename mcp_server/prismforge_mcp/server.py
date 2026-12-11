"""PrismForge MCP tools: compose a visual prompt and optionally render it."""
from __future__ import annotations

import base64
import binascii
import os
import re
import uuid
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

import httpx
from mcp.server.fastmcp import FastMCP, Image

mcp = FastMCP("prismforge")
Aspect = Literal["square", "landscape", "portrait", "16:9", "9:16"]
_SIZE = {"square": "1024x1024", "landscape": "1536x1024", "portrait": "1024x1536",
         "16:9": "1536x1024", "9:16": "1024x1536"}
_MAX_IMAGE_BYTES = 20 * 1024 * 1024

# v1.0.9: realistic + logical images. Shared rule text so MCP prompts enforce the
# same gates as SKILL.md.
NO_BAKED_IN_TEXT_RULE = (
    "NO text in the image: no words, no letters, no labels, no signs anywhere in the "
    "render. Image models garble words (e.g. 'Photovoltic' for 'Photovoltaic'). "
    "Leave clean empty space where overlay labels will be added AFTER rendering; "
    "overlay labels are typeset post-render with verified spelling (Pillow/SVG)."
)
LOGIC_CHAIN_RULE = (
    "Logic chain (write it first, render exactly this order): one left-to-right causal "
    "chain energy/material source -> conversion -> storage/transport -> output/endpoint. "
    "Every element sits on a plausible support/surface (mount, pad, wall) and energy/current "
    "follows ONE continuous path from source to endpoint. No floating objects, no invented "
    "cross-section stacks; internal steps shown as a single clean cut plane on the whole object."
)
BLENDER_PHOTOREAL_RULE = (
    "Blender-photoreal finish: real PBR materials named by type (tempered glass, anodised "
    "aluminium, silicon cells, brushed steel, copper, concrete), soft daylight/sky HDRI "
    "lighting with natural shadows, muted realistic background (real sky, ground, foliage). "
    "NOT glossy plastic toy render, NOT cartoon, NOT clay, NO glowing blobs, NO sparkles, "
    "NO fantasy glow."
)
QA_CHECKLIST_RULE = (
    "Render QA checklist (all must pass): (1) spelling — zero model-drawn words, overlay "
    "labels spell-checked; (2) logic — render follows the causal chain, one continuous path, "
    "everything supported; (3) realism — named PBR materials, daylight/sky light, muted "
    "natural background, no plastic toy look; (4) output paths are clean physical lines to a "
    "believable endpoint. Regenerate-once rule: on any failure, tighten the prompt and "
    "regenerate exactly once; never loop and never deliver a failed render as passing."
)


def build_logic_chain(steps: list[str]) -> str:
    """Return the mandatory one-line causal chain for a visual (v1.0.9)."""
    cleaned = [str(x).strip() for x in steps if str(x).strip()]
    if not cleaned:
        raise ValueError("logic chain needs at least one step")
    return " -> ".join(cleaned)


def qa_checklist() -> list[str]:
    """The four render QA gates every image must pass (v1.0.9)."""
    return [
        "spelling: zero model-drawn words; overlay labels spell-checked",
        "logic: causal chain order, one continuous path, every object supported",
        "realism: named PBR materials, daylight/sky light, muted natural background",
        "output paths: clean physical lines to a believable endpoint",
    ]


def compose_prompt(
    topic: str,
    key_points: list[str],
    audience: str = "general audience",
    format: str = "3D educational infographic",
    color_mapping: str = "Use a small, consistent high-contrast palette and state what each colour represents.",
    language: str = "English",
    aspect_ratio: str = "16:9",
    exact_labels: list[str] | None = None,
    source_facts: list[str] | None = None,
) -> str:
    """Pure prompt builder, kept separate so it can be tested without MCP or network access."""
    topic = topic.strip()
    if not topic:
        raise ValueError("topic must not be empty")
    if len(topic) > 300:
        raise ValueError("topic must be 300 characters or fewer")
    if len(key_points) > 12:
        raise ValueError("provide at most 12 key points")
    if len(exact_labels or []) > 12 or len(source_facts or []) > 20:
        raise ValueError("too many labels or source facts")

    points = [p.strip() for p in key_points if p.strip()]
    facts = [p.strip() for p in (source_facts or []) if p.strip()]
    labels = [p.strip() for p in (exact_labels or []) if p.strip()]
    if any(len(x) > 500 for x in points + facts):
        raise ValueError("each key point and source fact must be 500 characters or fewer")
    if any(len(x) > 80 for x in labels):
        raise ValueError("each exact label must be 80 characters or fewer")

    sections = [
        f"Create a {format.strip()} about: {topic}.",
        f"Viewer: {audience.strip() or 'general audience'}. Output language: {language.strip() or 'English'}.",
        f"Canvas: {aspect_ratio}. Make one clear focal subject, a useful camera angle, generous negative space, and a readable visual hierarchy.",
        "Visual direction: photorealistic cinematic 3D cutaway with rich cinematic colour grading (teal-orange grade), crisp focal detail. Beautiful but real-world.",
        BLENDER_PHOTOREAL_RULE,
        LOGIC_CHAIN_RULE,
        "Output/delivery rule: any energy, electricity, material or data output must be drawn as a neat physical line/path to a believable endpoint (thin overhead power lines on poles to houses, pipes, ducts). NEVER a messy glowing green cable blob, sparkles, lightning or glitter shower. Spell out the exact physical form in the prompt.",
        f"Colour coding: {color_mapping.strip() or 'Use a small, consistent high-contrast palette.'}",
        "Factual accuracy comes first. Show only the supplied facts and relationships. Keep component placement, sequence, labels, equations, units and arrow directions faithful. Do not invent facts or add decorative scientific symbols.",
    ]
    if facts:
        sections.append("Source facts to preserve exactly in meaning:\n" + "\n".join(f"- {x}" for x in facts))
    if points:
        sections.append("Essential visual points:\n" + "\n".join(f"- {x}" for x in points))
    if labels:
        sections.append("Overlay labels to add AFTER rendering (do NOT draw these words in the image; leave clean space for them; spelling below is verified and must be typeset exactly):\n" + "\n".join(f"- {x}" for x in labels) + "\n" + NO_BAKED_IN_TEXT_RULE)
    else:
        sections.append("No labels baked into the image. " + NO_BAKED_IN_TEXT_RULE)
    sections.append(QA_CHECKLIST_RULE)
    sections.append("Exclude: cartoon sticker look, clay render, glossy AI plastic, any baked-in text or misspelled/gibberish words, watermarks, logos, unrelated objects, floating unsupported objects, invented cross-section stacks, crowded panels, ambiguous arrows, inaccurate mechanisms, low contrast, excessive glow, messy glowing cable blobs, sparkles, lightning effects, fantasy glow, or tiny unreadable type.")
    return "\n\n".join(sections)



def safe_output_path(filename: str, output_dir: str, extension: str) -> Path:
    """Return a path contained under output_dir with a filename safe to write."""
    suffix = extension if extension in {".png", ".jpg", ".webp"} else ".png"
    stem = Path(filename).stem if filename.strip() else f"prismforge-{uuid.uuid4().hex[:10]}"
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip(".-_")[:80] or f"prismforge-{uuid.uuid4().hex[:10]}"
    root = Path(output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    path = (root / f"{stem}{suffix}").resolve()
    if not path.is_relative_to(root):
        raise ValueError("output filename must stay inside the output directory")
    return path


def _image_service_config() -> tuple[str, str, str]:
    base = os.environ.get("PRISMFORGE_IMAGE_API_URL", "").strip().rstrip("/")
    key = os.environ.get("PRISMFORGE_IMAGE_API_KEY", "").strip()
    model = os.environ.get("PRISMFORGE_IMAGE_MODEL", "").strip()
    if not base or not key or not model:
        raise ValueError("Rendering needs PRISMFORGE_IMAGE_API_URL, PRISMFORGE_IMAGE_API_KEY, and PRISMFORGE_IMAGE_MODEL. Prompt composition works without them.")
    parsed = urlparse(base)
    local_http = parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not local_http:
        raise ValueError("The image API URL must use HTTPS (HTTP is allowed only for localhost).")
    return base, key, model


async def _fetch_image(prompt: str, aspect_ratio: Aspect) -> tuple[bytes, str]:
    base, key, model = _image_service_config()
    endpoint = f"{base}/images/generations"
    payload = {"model": model, "prompt": prompt, "n": 1, "size": _SIZE[aspect_ratio], "response_format": "b64_json"}
    timeout = httpx.Timeout(120.0, connect=15.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        response = await client.post(endpoint, headers={"Authorization": f"Bearer {key}"}, json=payload)
        response.raise_for_status()
        data = response.json()
        rows = data.get("data") if isinstance(data, dict) else None
        if not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
            raise ValueError("Image service response did not contain data[0].")
        item = rows[0]
        if isinstance(item.get("b64_json"), str):
            try:
                raw = base64.b64decode(item["b64_json"], validate=True)
            except (binascii.Error, ValueError) as exc:
                raise ValueError("Image service returned invalid base64 image data.") from exc
            mime = "image/png"
        elif isinstance(item.get("url"), str):
            image_url = item["url"]
            parsed = urlparse(image_url)
            if parsed.scheme != "https" and not (parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}):
                raise ValueError("Image service returned a non-HTTPS image URL; refusing to fetch it.")
            downloaded = await client.get(image_url)
            downloaded.raise_for_status()
            raw = downloaded.content
            mime = downloaded.headers.get("content-type", "image/png").split(";", 1)[0].lower()
        else:
            raise ValueError("Image service response needs data[0].b64_json or data[0].url.")
    if not raw or len(raw) > _MAX_IMAGE_BYTES:
        raise ValueError("Image is empty or larger than the 20 MiB limit.")
    if mime not in {"image/png", "image/jpeg", "image/webp"}:
        raise ValueError(f"Unsupported image MIME type from service: {mime}")
    return raw, mime


@mcp.tool()
def compose_visual_prompt(
    topic: str,
    key_points: list[str],
    audience: str = "general audience",
    format: str = "3D educational infographic",
    color_mapping: str = "Use a small, consistent high-contrast palette and state what each colour represents.",
    language: str = "English",
    aspect_ratio: Aspect = "16:9",
    exact_labels: list[str] | None = None,
    source_facts: list[str] | None = None,
) -> str:
    """Compose a vivid, colour-coded 3D image prompt from a topic and verified facts."""
    return compose_prompt(topic, key_points, audience, format, color_mapping, language,
                          aspect_ratio, exact_labels, source_facts)






@mcp.tool()
async def render_visual(prompt: str, aspect_ratio: Aspect = "16:9", filename: str = "") -> Image:
    """Render one image through the configured OpenAI-compatible image endpoint and return it.

    v1.0.9: prompts should follow NO_BAKED_IN_TEXT_RULE + LOGIC_CHAIN_RULE; the caller
    must run QA_CHECKLIST_RULE on the result and regenerate once on failure."""
    if not prompt.strip():
        raise ValueError("prompt must not be empty")
    if len(prompt) > 12000:
        raise ValueError("prompt must be 12,000 characters or fewer")
    raw, mime = await _fetch_image(prompt, aspect_ratio)
    ext = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[mime]
    output_dir = os.environ.get("PRISMFORGE_OUTPUT_DIR", "./generated")
    destination = safe_output_path(filename, output_dir, ext)
    destination.write_bytes(raw)
    # FastMCP serializes this as MCP image content so the agent can inspect/use the result.
    return Image(data=raw, format=mime.split("/", 1)[1])


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
