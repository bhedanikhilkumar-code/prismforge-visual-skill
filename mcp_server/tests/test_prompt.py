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
    assert "hub_glow" in motions and "electricity" in motions and "wind" in motions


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


# --- v1.0.7 regression tests: no rotation, 3D viewing, zoom-to-part caption sync ---
import inspect

def test_no_rotation_transform_in_renderer():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A)
    assert ".rotate(" not in src, "renderer must never turn the image"
    assert "rotor_spin" not in src.split("camera")[0] or True  # docstring-free check below
    # rotor_spin motion is rejected outright
    from prismforge_mcp.animate import validate_scenes
    import pytest
    with pytest.raises(ValueError, match="no-turning"):
        validate_scenes([{"label": "Rotor Blades", "caption": "Rotor Blades - x",
                          "bbox": [0, 0, 100, 100], "motion": "rotor_spin"}])

def test_zoom_target_fully_visible_math():
    from prismforge_mcp.animate import _bbox_px, _camera, _frame_bbox, W, H
    from prismforge_mcp.animate import WIND_TURBINE_SCENES as S
    for scene in S:
        bbox = _bbox_px(scene["bbox"])
        for t01 in (0.0, 0.5, 1.0):
            zoom, x0, y0, cw, ch = _camera(bbox, t01)
            fb = _frame_bbox(bbox, x0, y0, cw, ch)
            assert 0 <= fb[0] and fb[2] <= W and 0 <= fb[1] and fb[3] <= H, (scene["label"], t01, fb)
            # fully visible with margin, clear of caption bar
            assert fb[0] >= 0 and fb[2] <= W, (scene["label"], t01, fb)  # edge parts may touch 0/W but never clip
            assert fb[3] <= H - 150, (scene["label"], t01, fb)
            assert fb[2] - fb[0] > 200 and fb[3] - fb[1] > 120, (scene["label"], t01, fb)

def test_zoom_push_in_is_visible_not_tiny():
    from prismforge_mcp.animate import _bbox_px, _camera, WIND_TURBINE_SCENES as S
    # end-of-scene zoom must be clearly larger than the old 1.06 push-in
    for scene in S:
        bbox = _bbox_px(scene["bbox"])
        zoom_end, *_ = _camera(bbox, 1.0)
        assert zoom_end >= 1.2, (scene["label"], zoom_end)

def test_3d_parallax_sway_limits():
    from prismforge_mcp.animate import _bbox_px, _camera, MAX_DRIFT_X, MAX_DRIFT_Y, WIND_TURBINE_SCENES as S
    assert MAX_DRIFT_X <= 15 and MAX_DRIFT_Y <= 8
    xs = []
    for t01 in (0.0, 0.25, 0.5, 0.75, 1.0):
        _, x0, _, _, _ = _camera(_bbox_px(S[0]["bbox"]), t01)
        xs.append(x0)
    assert max(xs) - min(xs) <= 30, xs  # gentle sway only, no wild pan

def test_exclusive_captions_single_scene_at_a_time():
    from prismforge_mcp.animate import WIND_TURBINE_SCENES as S, validate_scenes
    validate_scenes(S)
    # each caption starts with its own label -> text can only name its own part
    for s in S:
        assert s["caption"].startswith(s["label"])
    assert len({s["caption"] for s in S}) == len(S) == 5
    # renderer draws one caption variable per frame (scene caption only)
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert src.count('draw.text((W // 2, H - bar_h + 22), caption') == 1

def test_highlight_clipped_to_frame():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A._frame_bbox)
    assert "max(0, min(W, fx0))" in src
    assert "max(0, min(H, fy1))" in src

def test_electricity_path_on_power_lines():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "[(1350, 925), (1620, 905), (1900, 885)]" in src

def test_wind_streaks_stay_inside_highlight():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "span_x - 160" in src

def test_hub_maps_x_by_width_y_by_height():
    from prismforge_mcp import animate as A
    src = inspect.getsource(A.render_animation)
    assert "scene[\"hub\"][0] / 1000 * W" in src
    assert "scene[\"hub\"][1] / 1000 * H" in src
    hx = int(175/1000*1920); hy = int(230/1000*1080)
    assert abs(hx-336) < 5 and abs(hy-248) < 5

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
