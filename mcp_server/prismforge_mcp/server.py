"""PrismForge MCP tools: compose a visual prompt and optionally render it."""
from __future__ import annotations

import base64
import binascii
import json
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
        "Visual direction: photorealistic cinematic 3D cutaway with rich cinematic colour grading (teal-orange grade), believable industrial materials (brushed metal, copper, glass, painted steel), physically plausible lighting and shadows, crisp focal detail. Beautiful but real-world — never cartoon, never clay-render, never glossy AI-plastic.",
        "Output/delivery rule: any energy, electricity, material or data output must be drawn as a neat physical line/path to a believable endpoint (thin overhead power lines on poles to houses, pipes, ducts). NEVER a messy glowing green cable blob, sparkles, lightning or glitter shower. Spell out the exact physical form in the prompt.",
        f"Colour coding: {color_mapping.strip() or 'Use a small, consistent high-contrast palette.'}",
        "Factual accuracy comes first. Show only the supplied facts and relationships. Keep component placement, sequence, labels, equations, units and arrow directions faithful. Do not invent facts or add decorative scientific symbols.",
    ]
    if facts:
        sections.append("Source facts to preserve exactly in meaning:\n" + "\n".join(f"- {x}" for x in facts))
    if points:
        sections.append("Essential visual points:\n" + "\n".join(f"- {x}" for x in points))
    if labels:
        sections.append("Use only these short, exact labels (spell them exactly; add no other text):\n" + "\n".join(f"- {x}" for x in labels))
    else:
        sections.append("Use minimal text. If exact small labels cannot be rendered reliably, leave clean empty callout panels for accurate labels to be added afterward.")
    sections.append("Exclude: cartoon sticker look, clay render, glossy AI plastic, misspelled/gibberish text, watermarks, logos, unrelated objects, crowded panels, ambiguous arrows, inaccurate mechanisms, low contrast, excessive glow, messy glowing cable blobs, sparkles, lightning effects, or tiny unreadable type.")
    return "\n\n".join(sections)


def compose_animation_prompt(
    topic: str,
    key_points: list[str],
    audience: str = "general audience",
    language: str = "English",
    aspect_ratio: Aspect = "16:9",
    duration_s: int = 16,
    exact_labels: list[str] | None = None,
) -> str:
    """Pure animation-plan builder: object motion + one-by-one text reveal. Testable without MCP/network."""
    topic = topic.strip()
    if not topic:
        raise ValueError("topic must not be empty")
    if len(topic) > 300:
        raise ValueError("topic must be 300 characters or fewer")
    if len(key_points) > 8:
        raise ValueError("provide at most 8 key points")
    if len(exact_labels or []) > 12:
        raise ValueError("too many labels")
    if duration_s < 8 or duration_s > 30:
        raise ValueError("duration must be 8 to 30 seconds")
    points = [p.strip() for p in key_points if p.strip()]
    labels = [p.strip() for p in (exact_labels or []) if p.strip()]
    if any(len(x) > 300 for x in points):
        raise ValueError("each key point must be 300 characters or fewer")
    if any(len(x) > 80 for x in labels):
        raise ValueError("each exact label must be 80 characters or fewer")
    total = duration_s
    per = max(2.5, round(total / max(1, len(points) or 1), 1)) if points else round(total / 4, 1)
    sections = [
        f"Animate the approved PrismForge still about: {topic}. Output: {aspect_ratio}, ~{duration_s}s explainer video.",
        f"Viewer: {audience}. Caption language: {language}. Keep the still image's colour key, labels and technical truth exactly.",
        "3D viewing (NO rotation): slow push-in onto the exact part being explained + gentle side sway (few px) + depth-layer overlays travelling at a different speed (wind arrows, power dots, glow sweep). The still image itself never turns, tilts, warps or blurs. Zoom lands so the target is fully visible, centred and clear of the caption bar.",
        "Explanation: exactly ONE caption at a time (ONE BY ONE). The text on screen names the exact part in view and nothing else; the next text appears only when its own scene starts. Each caption starts with its exact label. Order must follow real flow: input -> mechanism -> conversion -> output endpoint.",
        f"Shot budget: {per}s per point. End on the output endpoint with title card held 1.5s.",
    ]
    if points:
        sections.append("One-by-one caption sequence (in order):\n" + "\n".join(f"{i+1}. {x}" for i, x in enumerate(points)))
    if labels:
        sections.append("Labels to light up in order:\n" + "\n".join(f"- {x}" for x in labels))
    sections.append("MANDATORY renderer: use MCP animate_visual with scenes (label + caption + bbox + motion) so motion is real: hub_glow / wind / electricity / pulse + 3D push-in viewing + spotlight + bottom-third captions. ROTATION IS FORBIDDEN: no turning/tilting/warping/blurring the still. Never deliver Ken-Burns zoom-only, never static captions over a zoomed still. Zoom target fully visible; caption names exactly the zoomed part. Demo must always show the approved still image together with the animation (never video alone). Exclude: auto-play without user consent, invented mechanisms, wrong arrow direction, wall-of-text, watermarks.")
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
def compose_animation_prompt_tool(
    topic: str,
    key_points: list[str],
    audience: str = "general audience",
    language: str = "English",
    aspect_ratio: Aspect = "16:9",
    duration_s: int = 16,
    exact_labels: list[str] | None = None,
) -> str:
    """Build the opt-in image→explainer-video plan: object motion + one-by-one text highlights."""
    return compose_animation_prompt(topic, key_points, audience, language, aspect_ratio, duration_s, exact_labels)


@mcp.tool()
def animate_visual(
    image_path: str,
    output_path: str,
    scenes_json: str,
    per_scene_s: float = 3.6,
) -> str:
    """Render an approved still into an explainer video with real object motion.

    scenes_json is a JSON list of 1-8 objects: label + caption (caption MUST start with its exact label - only that one caption shows, only in its scene), bbox [x0,y0,x1,y1] in 0-1000 coords,
    motion (hub_glow|wind|electricity|pulse), optional hub [x,y] for hub_glow. 3D viewing: push-in onto the bbox (fully visible) + few-px sway. NO rotation of the image.
    Needs ffmpeg + Pillow. Use this instead of Ken-Burns zoom-only.
    """
    import json as _json
    from prismforge_mcp.animate import render_animation, validate_scenes
    scenes = _json.loads(scenes_json)
    validate_scenes(scenes)
    out = render_animation(image_path, output_path, scenes, per_scene_s=per_scene_s)
    return str(out)


@mcp.tool()
async def render_visual(prompt: str, aspect_ratio: Aspect = "16:9", filename: str = "") -> Image:
    """Render one image through the configured OpenAI-compatible image endpoint and return it."""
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
