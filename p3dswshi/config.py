"""Facility for general configuration."""

from pathlib import Path



SOURCE_DIR = Path(__file__).parent

DATA_DIR = SOURCE_DIR / 'data'

PROJECT_SAMPLES_DIR = DATA_DIR / 'project_samples'
FONTS_DIR = DATA_DIR / 'fonts'
IMAGES_DIR = DATA_DIR / 'images'

CONFIG_PRC_FILEPATH = DATA_DIR / 'config.prc'


## anonymous class
Object = type('Object', (), {})

## object to hold app-wide references

REFS = Object()

REFS.project_path = PROJECT_SAMPLES_DIR / 'vignette'
REFS.vert_shader_path = None
REFS.frag_shader_path = None

REFS.shader_controls_key = 'frag'

REFS.states = Object()
REFS.state = None
REFS.next_state = None
