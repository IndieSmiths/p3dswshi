"""Facility for general configuration."""

from pathlib import Path



_this_folder = Path(__file__).parent

DATA_DIR = _this_folder / 'data'
SHADERS_DIR = DATA_DIR / 'shaders'

CONFIG_PRC_FILEPATH = DATA_DIR / 'config.prc'


## anonymous object to hold app wide references

REFS = type(

    ## name
    'Object',

    ## bases
    (),

    ## attributes

    {
        'shader_controls_key': 'frag'
    }

)
