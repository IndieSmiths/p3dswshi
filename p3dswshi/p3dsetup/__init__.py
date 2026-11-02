"""Setup for Panda3D and related objects/constants for general use."""

### standard library imports

import builtins

from enum import IntEnum


### third-party imports

from direct.showbase.ShowBase import ShowBase

from panda3d.core import loadPrcFile, WindowProperties


### local imports

from ..config import CONFIG_PRC_FILEPATH

from .basesetup import _setup_base_and_get_window_size

from .syntaxcolorsmanager import SyntaxColorsManager



### constants
ASPECT_RATIO = 16/9


### configuration loading
loadPrcFile(CONFIG_PRC_FILEPATH)


### reference builtins dict and its original contents

_builtins_dict = builtins.__dict__
_original_keys = frozenset(_builtins_dict.keys())

### instantiate and setup ShowBase;
###
### doing this will populate the builtins namespace with names to Panda3D
### objects, something we'll undo in the next step
base = ShowBase()

### remove names added by Panda3D from builtins
###
### as commented previously, Panda3D populates the builtins namespace with
### additional names; this measure, although useful for prototyping, is
### confusing for code meant to be published because the vast majority
### of people expect names in a given module to exist under one of these
### 03 scenarios:
###
### - language built-ins;
### - things defined locally (in the module being inspected);
### - things imported from other modules.
###
### and the names injected by Panda3D exist in neither of those scenarios,
### which makes the code confusing;
###
### even for people used to how Panda3D does things, I believe only having
### names defined under those 03 conditions are benefitial; for instance,
### checking the imports (if they are specific enough, hopefully) one may
### be able to anticipate what kind of operations are performed in a
### specific module; if names exist outside those scenarios, then a piece
### of code can do anything and is thus, completely unpredictable without
### careful inspection;

_additional_from_panda3d = {
    key: value
    for key, value in _builtins_dict.items()
    if key not in _original_keys
}

for _key in _additional_from_panda3d.keys():
    del _builtins_dict[_key]

### set ShowBase.exitFunc to a callable that will return the items
### to the builtins when ShowBase.userExit is called, that is, when
### quitting the app;
###
### this is important because Panda3D performs operations on exit
### that use some of those names

def on_exit():
    _builtins_dict.update(_additional_from_panda3d)

base.exitFunc = on_exit


### perfom extra setups for base and get resulting window size
WINDOW_SIZE = _setup_base_and_get_window_size(base, ASPECT_RATIO) 


### other constants/references/operations

## check whether key is pressed
is_key_pressed = base.mouseWatcherNode.is_button_down

## get mouse pos

_hm = base.mouseWatcherNode.hasMouse
_gm = base.mouseWatcherNode.getMouse
_subtrahends = 0, WINDOW_SIZE[1]


def get_mouse_pos():

    return (

        ### mouse pos representing the pixel on screen if hasMouse()

        [

            ((mouse_coord + 1) / 2 * win_dimension) - subtrahend

            for mouse_coord, win_dimension, subtrahend
            in zip(_gm(), WINDOW_SIZE, _subtrahends)

        ]

        if _hm()

        ### otherwise None
        else None 

    )

### enabling/disabling relative mouse mode

_active_relmouse_props = WindowProperties()
_active_relmouse_props.setCursorHidden(True)
_active_relmouse_props.setMouseMode(WindowProperties.M_relative)

def enable_relative_mouse_mode():
    base.win.requestProperties(_active_relmouse_props)


_inactive_relmouse_props = WindowProperties()
_inactive_relmouse_props.setCursorHidden(False)
_inactive_relmouse_props.setMouseMode(WindowProperties.M_absolute)

def disable_relative_mouse_mode():
    base.win.requestProperties(_inactive_relmouse_props)


## anchor where to parent other gui anchors and elements
gui_anchor_np = base.pixel2d.attachNewNode('gui_anchor_np')


## IntEnum defining available layers (sort order) for 2D elements
Layers2D = IntEnum('Layers2D', 'ONE TWO')

## text-related setups

# fixed width font
FIXED_WIDTH_FONT = base.loader.loadFont('models/cmtt12.egg')

# instantiate and reference custom class to set/reset syntax highlighting
# text properties as requested
#
# also set the 'default' style

SYNTAX_COLORS_MANAGER = SyntaxColorsManager(base.setBackgroundColor)
SYNTAX_COLORS_MANAGER.set_style('default')
