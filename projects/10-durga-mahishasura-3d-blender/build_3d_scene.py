"""Blender 5.x Python (bpy) script: Build & animate 3D Maa Durga vs Mahishasura in EEVEE."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"c:\Users\admin\Desktop\Video\projects\10-durga-mahishasura-3d-blender")
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
BLEND_OUT = ROOT / "durga_mahishasura.blend"
PREVIEW_PNG = ROOT / "renders" / "previews" / "blender_3d_preview.png"
SILENT_MP4 = ROOT / "renders" / "final" / "durga_3d_silent.mp4"


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, color: tuple, metallic: float = 0.0, roughness: float = 0.45, emission: tuple | None = None, emission_str: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str
    return mat


def add_mesh(kind: str, name: str, loc: tuple, scale: tuple = (1, 1, 1), rot: tuple = (0, 0, 0), mat=None, parent=None):
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, location=loc, rotation=rot)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=24, location=loc, rotation=rot)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc, rotation=rot)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=36, minor_segments=14, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def build_environment(mats: dict) -> None:
    # World sky: deep cosmic indigo-crimson gradient
    world = bpy.data.worlds.new("MythWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.04, 0.02, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    # Temple Arena Floor
    add_mesh("cylinder", "ArenaFloor", (0, 0, -0.15), (9.0, 9.0, 0.15), mat=mats["stone"])
    add_mesh("cylinder", "InnerDais", (0, 0, 0.02), (4.5, 4.5, 0.08), mat=mats["gold_trim"])

    # 4 Carved Temple Pillars in background
    for i, (px, py) in enumerate([(-3.8, 3.6), (-1.4, 4.4), (1.4, 4.4), (3.8, 3.6)]):
        add_mesh("cylinder", f"Pillar_{i}", (px, py, 2.4), (0.35, 0.35, 2.4), mat=mats["stone"])
        add_mesh("cylinder", f"PillarBase_{i}", (px, py, 0.25), (0.50, 0.50, 0.25), mat=mats["gold_trim"])

    # Back arch lintel
    add_mesh("cube", "TempleLintel", (0, 4.4, 5.0), (4.8, 0.4, 0.35), mat=mats["gold_trim"])

    # 2 Glowing Temple Braziers / Diyas
    for idx, (bx, by) in enumerate([(-2.8, 1.8), (2.8, 1.8)]):
        add_mesh("cylinder", f"Brazier_{idx}", (bx, by, 0.45), (0.32, 0.32, 0.45), mat=mats["gold_trim"])
        add_mesh("sphere", f"Flame_{idx}", (bx, by, 1.05), (0.22, 0.22, 0.34), mat=mats["glow_gold"])


def build_durga(mats: dict):
    root = bpy.data.objects.new("MaaDurga_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = (-1.35, 0.0, 0.08)

    # Sari Skirt + Torso
    add_mesh("cone", "Durga_Skirt", (0, 0, 0.72), (0.58, 0.58, 0.72), mat=mats["crimson"], parent=root)
    add_mesh("torus", "Durga_Hem", (0, 0, 0.12), (0.56, 0.56, 0.12), mat=mats["gold"], parent=root)
    add_mesh("cylinder", "Durga_Torso", (0, 0, 1.55), (0.28, 0.22, 0.34), mat=mats["crimson"], parent=root)
    # Head + Mukuta Crown + Halo
    add_mesh("sphere", "Durga_Head", (0, 0, 2.12), (0.23, 0.23, 0.25), mat=mats["durga_skin"], parent=root)
    add_mesh("cone", "Durga_Crown", (0, 0, 2.52), (0.20, 0.20, 0.32), mat=mats["gold"], parent=root)
    halo = add_mesh("torus", "Durga_Halo", (0, 0.25, 2.18), (0.92, 0.92, 0.25), rot=(math.pi / 2, 0, 0), mat=mats["glow_gold"], parent=root)

    # 4 Arms + Trishul + Spinning Chakra
    trishul_arm = add_mesh("cylinder", "Durga_Arm_Trishul", (0.45, 0, 1.72), (0.07, 0.07, 0.42), rot=(0, -0.75, 0), mat=mats["durga_skin"], parent=root)
    add_mesh("cylinder", "Trishul_Shaft", (0.22, 0, 0.2), (0.035, 0.035, 1.35), rot=(0, 0.75, 0), mat=mats["gold"], parent=trishul_arm)
    add_mesh("cone", "Trishul_Tip", (0.85, 0, 1.35), (0.09, 0.04, 0.26), rot=(0, 0.1, 0), mat=mats["glow_gold"], parent=trishul_arm)

    add_mesh("cylinder", "Durga_Arm_Chakra", (-0.48, 0, 1.78), (0.07, 0.07, 0.40), rot=(0, 0.85, 0), mat=mats["durga_skin"], parent=root)
    chakra = add_mesh("torus", "Sudarshana_Chakra", (-0.82, -0.1, 2.08), (0.28, 0.28, 0.28), rot=(math.pi / 2, 0, 0), mat=mats["glow_gold"], parent=root)

    add_mesh("cylinder", "Durga_Arm_Lotus", (-0.42, -0.15, 1.38), (0.065, 0.065, 0.32), rot=(0.4, 0.6, 0), mat=mats["durga_skin"], parent=root)
    add_mesh("cylinder", "Durga_Arm_Abhaya", (0.42, -0.18, 1.38), (0.065, 0.065, 0.32), rot=(0.4, -0.6, 0), mat=mats["durga_skin"], parent=root)

    # Lion (Simha) beside Maa Durga
    simha = bpy.data.objects.new("Simha_Root", None)
    bpy.context.collection.objects.link(simha)
    simha.parent = root
    simha.location = (-0.85, -0.35, 0.0)
    add_mesh("cube", "Simha_Body", (0, 0, 0.55), (0.42, 0.26, 0.26), mat=mats["gold"], parent=simha)
    add_mesh("sphere", "Simha_Mane", (0.42, 0, 0.75), (0.34, 0.32, 0.34), mat=mats["crimson"], parent=simha)
    add_mesh("sphere", "Simha_Head", (0.55, 0, 0.78), (0.24, 0.22, 0.24), mat=mats["gold"], parent=simha)

    return root, trishul_arm, chakra, halo


def build_mahishasura(mats: dict):
    root = bpy.data.objects.new("Mahishasura_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = (1.45, 0.0, 0.08)

    # Armored legs & dhoti
    add_mesh("cylinder", "Asura_LegL", (-0.22, 0, 0.45), (0.12, 0.12, 0.45), mat=mats["asura_skin"], parent=root)
    add_mesh("cylinder", "Asura_LegR", (0.22, 0, 0.45), (0.12, 0.12, 0.45), mat=mats["asura_skin"], parent=root)
    add_mesh("cone", "Asura_ArmorSkirt", (0, 0, 0.85), (0.48, 0.42, 0.45), mat=mats["crimson"], parent=root)
    add_mesh("cube", "Asura_Torso", (0, 0, 1.52), (0.42, 0.26, 0.42), mat=mats["asura_armor"], parent=root)

    # Head + Curved Buffalo Horns + Glowing Red Eyes
    add_mesh("sphere", "Asura_Head", (0, 0, 2.15), (0.26, 0.25, 0.28), mat=mats["asura_skin"], parent=root)
    add_mesh("cone", "Asura_HornL", (-0.34, 0, 2.42), (0.09, 0.09, 0.36), rot=(0, 0.7, 0), mat=mats["horn_dark"], parent=root)
    add_mesh("cone", "Asura_HornR", (0.34, 0, 2.42), (0.09, 0.09, 0.36), rot=(0, -0.7, 0), mat=mats["horn_dark"], parent=root)
    add_mesh("sphere", "Asura_EyeL", (-0.10, -0.22, 2.18), (0.045, 0.03, 0.035), mat=mats["glow_red"], parent=root)
    add_mesh("sphere", "Asura_EyeR", (0.10, -0.22, 2.18), (0.045, 0.03, 0.035), mat=mats["glow_red"], parent=root)

    # Weapon Arm + Mace
    weapon_arm = add_mesh("cylinder", "Asura_WeaponArm", (-0.52, -0.05, 1.72), (0.09, 0.09, 0.42), rot=(0.2, 0.75, 0), mat=mats["asura_skin"], parent=root)
    add_mesh("cylinder", "Asura_Mace", (-0.18, 0, 0.35), (0.04, 0.04, 0.65), mat=mats["gold"], parent=weapon_arm)
    add_mesh("sphere", "Asura_MaceHead", (-0.18, 0, 1.0), (0.18, 0.18, 0.18), mat=mats["horn_dark"], parent=weapon_arm)

    return root, weapon_arm


def setup_lighting_and_camera():
    # Key warm spotlight
    bpy.ops.object.light_add(type="AREA", location=(-1.5, -3.5, 4.5))
    key = bpy.context.active_object
    key.data.energy = 320
    key.data.size = 3.0
    key.data.color = (1.0, 0.85, 0.60)
    key.rotation_euler = (0.75, 0.0, -0.2)

    # Rim golden backlight
    bpy.ops.object.light_add(type="SPOT", location=(0.0, 4.0, 4.2))
    rim = bpy.context.active_object
    rim.data.energy = 500
    rim.data.color = (1.0, 0.72, 0.25)
    rim.rotation_euler = (-0.85, 0.0, math.pi)

    # Camera (9:16 portrait)
    bpy.ops.object.camera_add(location=(0.0, -6.8, 1.85), rotation=(math.radians(84), 0.0, 0.0))
    cam = bpy.context.active_object
    cam.data.lens = 42
    bpy.context.scene.camera = cam
    return cam


def keyframe_animation(timing: dict, cam, durga_parts, asura_parts) -> int:
    scene = bpy.context.scene
    fps = 30
    scene.render.fps = fps
    total_dur = float(timing["total_duration"])
    total_frames = int(round(total_dur * fps))
    scene.frame_start = 1
    scene.frame_end = total_frames

    durga_root, trishul_arm, chakra, halo = durga_parts
    asura_root, weapon_arm = asura_parts
    sc = {s["id"]: s for s in timing["scenes"]}

    def f(sec: float) -> int:
        return max(1, min(total_frames, int(round(sec * fps)) + 1))

    # Chakra continuous spin
    chakra.rotation_euler = (math.pi / 2, 0, 0)
    chakra.keyframe_insert(data_path="rotation_euler", frame=1)
    chakra.rotation_euler = (math.pi / 2, 0, math.pi * 16)
    chakra.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    # Camera beats across the 5 scenes
    cam_keys = [
        (1, (0.0, -7.2, 1.95), (math.radians(84), 0, 0)),
        (f(sc[1]["scene_end"]), (0.0, -5.8, 1.85), (math.radians(85), 0, 0)),
        (f(sc[2]["scene_start"] + 0.5), (1.35, -4.6, 1.85), (math.radians(86), 0, math.radians(6))),
        (f(sc[2]["scene_end"]), (1.45, -4.2, 1.90), (math.radians(87), 0, math.radians(8))),
        (f(sc[3]["scene_start"] + 0.6), (-1.25, -4.6, 1.80), (math.radians(87), 0, math.radians(-6))),
        (f(sc[3]["scene_end"]), (-1.35, -4.2, 1.90), (math.radians(88), 0, math.radians(-8))),
        (f(sc[4]["scene_start"] + 0.4), (0.0, -5.4, 1.85), (math.radians(86), 0, 0)),
        (f(sc[4]["scene_end"]), (0.0, -4.9, 1.95), (math.radians(87), 0, 0)),
        (f(sc[5]["scene_start"] + 0.6), (-0.45, -5.0, 1.90), (math.radians(87), 0, math.radians(-2))),
        (total_frames, (-0.2, -5.8, 2.00), (math.radians(85), 0, 0)),
    ]
    for fr, loc, rot in cam_keys:
        cam.location = loc
        cam.rotation_euler = rot
        cam.keyframe_insert(data_path="location", frame=fr)
        cam.keyframe_insert(data_path="rotation_euler", frame=fr)

    # Mahishasura raises mace in S2, recoils in S4-S5
    asura_root.location = (1.45, 0.0, 0.08)
    asura_root.rotation_euler = (0, 0, 0)
    asura_root.keyframe_insert(data_path="location", frame=1)
    asura_root.keyframe_insert(data_path="rotation_euler", frame=1)

    weapon_arm.rotation_euler = (0.2, 0.75, 0)
    weapon_arm.keyframe_insert(data_path="rotation_euler", frame=f(sc[2]["scene_start"]))
    weapon_arm.rotation_euler = (0.5, 1.25, 0)
    weapon_arm.keyframe_insert(data_path="rotation_euler", frame=f(sc[2]["scene_start"] + 2.0))

    # Battle clash in S4: Durga advances slightly, Mahishasura knocked back
    durga_root.location = (-1.35, 0.0, 0.08)
    durga_root.keyframe_insert(data_path="location", frame=f(sc[4]["scene_start"]))
    durga_root.location = (-0.55, 0.0, 0.08)
    durga_root.keyframe_insert(data_path="location", frame=f(sc[4]["scene_start"] + 1.8))
    durga_root.location = (0.0, 0.0, 0.08)
    durga_root.keyframe_insert(data_path="location", frame=f(sc[5]["scene_start"] + 0.8))

    asura_root.location = (1.45, 0.0, 0.08)
    asura_root.rotation_euler = (0, 0, 0)
    asura_root.keyframe_insert(data_path="location", frame=f(sc[4]["scene_start"] + 0.8))
    asura_root.keyframe_insert(data_path="rotation_euler", frame=f(sc[4]["scene_start"] + 0.8))

    asura_root.location = (2.8, 0.6, 0.08)
    asura_root.rotation_euler = (0.25, 0.35, -0.3)
    asura_root.keyframe_insert(data_path="location", frame=f(sc[4]["scene_end"]))
    asura_root.keyframe_insert(data_path="rotation_euler", frame=f(sc[4]["scene_end"]))

    return total_frames


def main() -> None:
    mode = sys.argv[-1] if len(sys.argv) > 1 else "preview"
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))

    clear_scene()
    mats = {
        "stone": make_mat("Stone", (0.09, 0.08, 0.11), metallic=0.1, roughness=0.35),
        "gold_trim": make_mat("GoldTrim", (0.72, 0.50, 0.14), metallic=0.85, roughness=0.28),
        "gold": make_mat("Gold", (0.95, 0.72, 0.18), metallic=0.92, roughness=0.22),
        "crimson": make_mat("Crimson", (0.68, 0.08, 0.08), metallic=0.1, roughness=0.45),
        "durga_skin": make_mat("DurgaSkin", (0.88, 0.62, 0.30), metallic=0.05, roughness=0.40),
        "asura_skin": make_mat("AsuraSkin", (0.18, 0.20, 0.30), metallic=0.15, roughness=0.42),
        "asura_armor": make_mat("AsuraArmor", (0.12, 0.12, 0.18), metallic=0.80, roughness=0.32),
        "horn_dark": make_mat("HornDark", (0.05, 0.04, 0.05), metallic=0.3, roughness=0.28),
        "glow_gold": make_mat("GlowGold", (1.0, 0.78, 0.25), emission=(1.0, 0.75, 0.22), emission_str=5.5),
        "glow_red": make_mat("GlowRed", (1.0, 0.12, 0.08), emission=(1.0, 0.10, 0.05), emission_str=6.0),
    }

    build_environment(mats)
    durga_parts = build_durga(mats)
    asura_parts = build_mahishasura(mats)
    cam = setup_lighting_and_camera()
    keyframe_animation(timing, cam, durga_parts, asura_parts)

    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved editable .blend: {BLEND_OUT}")

    if mode == "preview":
        PREVIEW_PNG.parent.mkdir(parents=True, exist_ok=True)
        scene.frame_set(15)
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(PREVIEW_PNG)
        bpy.ops.render.render(write_still=True)
        print(f"Saved 3D preview still: {PREVIEW_PNG}")
    elif mode == "render":
        SILENT_MP4.parent.mkdir(parents=True, exist_ok=True)
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.filepath = str(SILENT_MP4)
        bpy.ops.render.render(animation=True)
        print(f"Rendered 3D silent MP4: {SILENT_MP4}")


if __name__ == "__main__":
    main()
