import pytest

from prismforge_mcp.server import compose_animation_prompt, compose_prompt, safe_output_path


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


def test_animation_includes_order_and_motion():
    anim = compose_animation_prompt(
        "Wind turbine to grid",
        ["Wind turns rotor blades", "Gearbox speeds up shaft", "Generator makes electricity", "Power lines carry it to houses"],
        duration_s=16,
        exact_labels=["Rotor Blades", "Gearbox", "Generator"],
    )
    assert "Wind turbine to grid" in anim
    assert "ONE BY ONE" in anim
    assert "Wind turns rotor blades" in anim
    assert "Rotor Blades" in anim
    assert "16s" in anim


def test_animation_rejects_bad_inputs():
    with pytest.raises(ValueError, match="topic"):
        compose_animation_prompt("  ", [])
    with pytest.raises(ValueError, match="8 key points"):
        compose_animation_prompt("Topic", [str(i) for i in range(9)])
    with pytest.raises(ValueError, match="8 to 30"):
        compose_animation_prompt("Topic", [], duration_s=5)
