import pytest

from prismforge_mcp.server import (
    build_logic_chain,
    compose_prompt,
    qa_checklist,
    safe_output_path,
)


def test_prompt_includes_topic_facts_palette_and_exact_labels():
    prompt = compose_prompt(
        "Optical fibre total internal reflection",
        ["Light reflects at the core-cladding boundary"],
        color_mapping="Amber = light; blue = cladding",
        language="Gujarati",
        exact_labels=["Core", "Cladding"],
        source_facts=["The core refractive index is greater than the cladding index."],
    )
    assert "Optical fibre total internal reflection" in prompt
    assert "Amber = light; blue = cladding" in prompt
    assert "Output language: Gujarati" in prompt
    assert "The core refractive index is greater than the cladding index." in prompt
    assert "Core" in prompt and "Cladding" in prompt
    assert "Factual accuracy comes first" in prompt


def test_prompt_rejects_empty_topic_and_too_many_points():
    with pytest.raises(ValueError, match="topic"):
        compose_prompt("  ", [])
    with pytest.raises(ValueError, match="12 key points"):
        compose_prompt("Topic", [str(i) for i in range(13)])


def test_prompt_rejects_oversized_label():
    with pytest.raises(ValueError, match="80 characters"):
        compose_prompt("Topic", [], exact_labels=["x" * 81])


def test_output_path_is_sanitized_and_confined(tmp_path):
    path = safe_output_path("../../My topic?.png", str(tmp_path), ".png")
    assert path.parent == tmp_path.resolve()
    assert path.name == "My-topic.png"


def test_output_path_uses_generated_name_for_empty_filename(tmp_path):
    path = safe_output_path("", str(tmp_path), ".webp")
    assert path.parent == tmp_path.resolve()
    assert path.suffix == ".webp"
    assert path.name.startswith("prismforge-")

def test_prompt_forbids_baked_in_text_and_keeps_labels_for_overlay():
    prompt = compose_prompt(
        "How a Solar Panel Works",
        ["Sunlight hits photovoltaic cells"],
        exact_labels=["Photovoltaic Panel", "Inverter", "Battery", "Home"],
    )
    assert "NO text in the image" in prompt
    assert "do NOT draw these words in the image" in prompt
    assert "Photovoltaic Panel" in prompt
    assert "spelling below is verified" in prompt
    assert "typeset post-render" in prompt


def test_prompt_includes_logic_chain_blender_photoreal_and_qa_gate():
    prompt = compose_prompt("How a Solar Panel Works", ["Sunlight to home"])
    assert "Logic chain (write it first, render exactly this order)" in prompt
    assert "ONE continuous path" in prompt
    assert "Blender-photoreal finish" in prompt
    assert "tempered glass" in prompt and "anodised" in prompt
    assert "Render QA checklist" in prompt
    assert "Regenerate-once rule" in prompt


def test_build_logic_chain_and_qa_checklist_helpers():
    assert build_logic_chain(["sunlight", "panel", "inverter", "home"]) == "sunlight -> panel -> inverter -> home"
    checks = qa_checklist()
    assert len(checks) == 4
    assert checks[0].startswith("spelling:")
    assert checks[1].startswith("logic:")
    assert checks[2].startswith("realism:")
    assert checks[3].startswith("output paths:")
    with pytest.raises(ValueError, match="logic chain"):
        build_logic_chain([])

