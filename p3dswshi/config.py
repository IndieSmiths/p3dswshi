"""Facility for general configuration."""

from pathlib import Path



_this_folder = Path(__file__).parent

DATA_DIR = _this_folder / 'data'

PROJECT_SAMPLES_DIR = DATA_DIR / 'project_samples'
FONTS_DIR = DATA_DIR / 'fonts'

CONFIG_PRC_FILEPATH = DATA_DIR / 'config.prc'


## anonymous class
Object = type('Object', (), {})

## object to hold app-wide references

REFS = Object()
REFS.project_path = PROJECT_SAMPLES_DIR / 'vignette'
REFS.shader_controls_key = 'frag'
REFS.states = Object()
REFS.state = None
REFS.next_state = None
