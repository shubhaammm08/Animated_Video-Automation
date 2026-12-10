"""Scene registry package."""
from scenes.scene_01_hook import render_scene_01
from scenes.scene_02_guess import render_scene_02
from scenes.scene_03_error import render_scene_03
from scenes.scene_04_backprop import render_scene_04
from scenes.scene_05_loop import render_scene_05
from scenes.scene_06_cta import render_scene_06

SCENE_RENDERERS = {
    1: render_scene_01,
    2: render_scene_02,
    3: render_scene_03,
    4: render_scene_04,
    5: render_scene_05,
    6: render_scene_06,
}
