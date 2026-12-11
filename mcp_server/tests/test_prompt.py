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


def test_animation_plan_forbids_ken_burns_only():
    anim = compose_animation_prompt("Wind turbine", ["Wind turns rotor"], duration_s=16)
    assert "Ken-Burns zoom-only" in anim
    assert "animate_visual" in anim
    assert "never video alone" in anim


def test_validate_scenes_rejects_bad_bbox():
    from prismforge_mcp.animate import validate_scenes
    with pytest.raises(ValueError):
        validate_scenes([{"caption": "x", "bbox": [0, 0, 0, 100]}])
    with pytest.raises(ValueError):
        validate_scenes([{"caption": "", "bbox": [0, 0, 100, 100]}])


def test_wind_turbine_defaults_cover_flow():
    from prismforge_mcp.animate import WIND_TURBINE_SCENES, validate_scenes
    validate_scenes(WIND_TURBINE_SCENES)
    motions = [s["motion"] for s in WIND_TURBINE_SCENES]
    assert "rotor_spin" in motions and "electricity" in motions and "wind" in motions


def test_validate_scenes_requires_caption_text_sync():
    from prismforge_mcp.animate import validate_scenes
    with pytest.raises(ValueError, match='label'):
        validate_scenes([{'label': 'Gearbox', 'caption': 'Random text', 'bbox': [0, 0, 100, 100]}])
    with pytest.raises(ValueError, match='label'):
        validate_scenes([{'caption': 'Gearbox - x', 'bbox': [0, 0, 100, 100]}])
    with pytest.raises(ValueError, match='duplicate'):
        validate_scenes([
            {'label': 'A', 'caption': 'A - one', 'bbox': [0, 0, 100, 100]},
            {'label': 'A', 'caption': 'A - two', 'bbox': [100, 0, 200, 100]},
        ])


def test_wind_turbine_defaults_are_caption_synced():
    from prismforge_mcp.animate import WIND_TURBINE_SCENES, validate_scenes
    validate_scenes(WIND_TURBINE_SCENES)
    expected = ['Wind In', 'Rotor Blades', 'Gearbox', 'Generator', 'Electricity Output to Grid']
    assert [s['label'] for s in WIND_TURBINE_SCENES] == expected
    for s in WIND_TURBINE_SCENES:
        assert s['caption'].startswith(s['label'])
    assert len({s['caption'] for s in WIND_TURBINE_SCENES}) == len(WIND_TURBINE_SCENES)


# --- v1.0.6 regression tests: v1.0.5 demo-v3 motion/coordinate bugs ---
import inspect

def test_hub_y_uses_height_not_width():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    # hub must scale x by W and y by H (v1.0.5 scaled y by W, pushing the disc ~230px
    # below the hub onto the blade edge)
    assert "int(scene[\"hub\"][0] / 1000 * W)" in src
    assert "int(scene[\"hub\"][1] / 1000 * H)" in src
    # geometric check of the default hub mapping
    hx = int(175/1000*1920); hy = int(230/1000*1080)
    assert abs(hx-336) < 5 and abs(hy-248) < 5

def test_wind_streaks_stay_inside_highlight():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "span_x - 160" in src  # fully inside fb
    assert "% (W + 400)" not in src  # old full-width streaks removed

def test_electricity_path_on_power_lines():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "[(1350, 925), (1620, 905), (1900, 885)]" in src

def test_highlight_clipped_to_frame():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "max(0, min(W, fb[0]))" in src
    assert "max(0, min(H, fb[3]))" in src

def test_zoom_push_in_is_gentle():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "1.0 + 0.06 * t01" in src

def test_wind_turbine_bboxes_tuned_to_parts():
    from prismforge_mcp.animate import WIND_TURBINE_SCENES as S
    g = [s for s in S if s["label"]=="Gearbox"][0]["bbox"]
    gen = [s for s in S if s["label"]=="Generator"][0]["bbox"]
    e = [s for s in S if s["label"]=="Electricity Output to Grid"][0]["bbox"]
    r = [s for s in S if s["label"]=="Rotor Blades"][0]
    assert g[1] <= 170 and g[3] <= 440, g
    assert gen[0] >= 600 and gen[3] <= 440, gen
    assert e[2] == 1000 and e[3] <= 870, e
    assert r["hub"] == [175, 230], r

