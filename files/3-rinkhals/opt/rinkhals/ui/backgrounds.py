"""Rinkhals Custom screen backgrounds (pure data, no LVGL dependency).

Backgrounds are generated programmatically from these palettes - no
third-party artwork, logos or fonts. The user picks one in
Manage apps > Rinkhals Custom > Background; the choice is stored in
/useremain/home/rinkhals/apps/66-rinkhals-custom.config and read at UI
start. RINKHALS_BACKGROUND overrides it (useful for testing).
"""
import json
import os

DEFAULT_BACKGROUND = 'custom-navy'

CONFIG_PATHS = [
    '/useremain/home/rinkhals/apps/66-rinkhals-custom.config',
    '/tmp/rinkhals/apps/66-rinkhals-custom.config',
]

# name -> palette. Colors are (r, g, b); pattern is a hint for preview
# generation (tools/generate_backgrounds.py), radius/border shape buttons.
BACKGROUNDS = {
    'custom-navy': {
        'display': 'Rinkhals Custom (deep navy)',
        'background': (0, 18, 48), 'background_to': (0, 64, 96),
        'primary': (0, 230, 180), 'secondary': (0, 160, 255),
        'text': (255, 255, 255), 'subtitle': (170, 220, 255),
        'title_bar': (0, 10, 32), 'radius': 2, 'border_width': 3,
        'pattern': 'gradient',
    },
    'geometry-dash': {
        'display': 'Geometry Dash menu',
        'background': (0, 26, 77), 'background_to': (0, 8, 20),
        'primary': (0, 230, 118), 'secondary': (0, 191, 255),
        'text': (255, 255, 255), 'subtitle': (160, 220, 255),
        'title_bar': (0, 13, 46), 'radius': 2, 'border_width': 5,
        'pattern': 'grid',
    },
    'geometry-dash-christmas': {
        'display': 'Geometry Dash Christmas',
        'background': (8, 40, 24), 'background_to': (60, 8, 16),
        'primary': (0, 200, 83), 'secondary': (255, 64, 64),
        'text': (255, 255, 255), 'subtitle': (200, 255, 220),
        'title_bar': (6, 28, 16), 'radius': 2, 'border_width': 5,
        'pattern': 'dots',
    },
    'neon-night': {
        'display': 'Neon Night',
        'background': (5, 0, 16), 'background_to': (32, 0, 64),
        'primary': (255, 46, 166), 'secondary': (0, 229, 255),
        'text': (255, 255, 255), 'subtitle': (220, 180, 255),
        'title_bar': (10, 0, 28), 'radius': 8, 'border_width': 3,
        'pattern': 'stripes',
    },
    'minecraft': {
        'display': 'Minecraft blocks',
        'background': (32, 48, 24), 'background_to': (64, 44, 24),
        'primary': (96, 200, 64), 'secondary': (160, 112, 64),
        'text': (255, 255, 255), 'subtitle': (210, 235, 190),
        'title_bar': (24, 36, 18), 'radius': 0, 'border_width': 4,
        'pattern': 'checker',
    },
    'clean-light': {
        'display': 'Clean Light',
        'background': (238, 242, 246), 'background_to': (214, 224, 234),
        'primary': (0, 128, 200), 'secondary': (0, 180, 140),
        'text': (24, 32, 40), 'subtitle': (90, 105, 120),
        'title_bar': (226, 233, 240), 'radius': 12, 'border_width': 2,
        'pattern': 'gradient',
    },
}


def get_background(name):
    """Return (name, palette), falling back to the default background."""
    if name in BACKGROUNDS:
        return name, BACKGROUNDS[name]
    return DEFAULT_BACKGROUND, BACKGROUNDS[DEFAULT_BACKGROUND]


def load_background_name(config_paths=None, environ=None):
    environ = os.environ if environ is None else environ
    name = environ.get('RINKHALS_BACKGROUND')
    if name in BACKGROUNDS:
        return name
    for path in (config_paths or CONFIG_PATHS):
        try:
            with open(path, 'r') as f:
                name = json.load(f).get('background')
        except Exception:
            continue
        if name in BACKGROUNDS:
            return name
    return DEFAULT_BACKGROUND
