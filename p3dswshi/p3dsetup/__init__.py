"""Setup for Panda3D and related objects/constants for general use."""

### standard library imports

import builtins

from enum import IntEnum

from itertools import count

from functools import partial


### third-party imports

from direct.showbase.ShowBase import ShowBase

from direct.gui.OnscreenText import OnscreenText

from direct.interval.LerpInterval import LerpPosInterval
from direct.interval.IntervalGlobal import Sequence, Wait

from panda3d.core import (
    loadPrcFile,
    WindowProperties,
    Filename,
    TextNode,
)


### local imports

from ..config import CONFIG_PRC_FILEPATH, FONTS_DIR

from ..ourstdlibs.pyl import load_pyl

from ..pixel2dnputils.posmgmt import NodePath2DPosManager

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

## enabling/disabling mouse visibility

_hide_cursor_props = WindowProperties()
_hide_cursor_props.setCursorHidden(True)

def hide_cursor():
    base.win.requestProperties(_hide_cursor_props)


_show_cursor_props = WindowProperties()
_show_cursor_props.setCursorHidden(False)

def show_cursor():
    base.win.requestProperties(_show_cursor_props)


## enabling/disabling keystroke events (for text input)

def enable_keystroke_events():
    base.buttonThrowers[0].node().setKeystrokeEvent('keystroke')

def disable_keystroke_events():
    base.buttonThrowers[0].node().setKeystrokeEvent('')

## anchor where to parent other gui anchors and elements
gui_anchor_np = base.pixel2d.attachNewNode('gui_anchor_np')


## IntEnum defining available layers (sort order) for 2D elements (some)

Layers2D = (

    IntEnum(

        'Layers2D',

        zip(

            (

                'SWSHI', # shader controls (text and widgets)
                'FOREGROUND_VISUALS', # elements like the contextbar
                'TEMPORARY_PANELS', # elements like the file browser
                'DIALOGS',
                'TYPED_TEXT',
                'STATUS_OSCT',
            ),

            count(start=1),

        )

    )

)


## text-related setups

# fixed width font

SANS_FONT_PATH = FONTS_DIR / 'noto_sans_medium.ttf'
MONO_SANS_FONT_PATH = FONTS_DIR / 'noto_sans_mono_medium.ttf'

ICON_FONT_PATH = FONTS_DIR / 'elusive_icons.ttf'
NAME_TO_ICON_CHAR_MAP = load_pyl(FONTS_DIR / 'elusive_icons.pyl')

MONO_SANS_FONT = base.loader.loadFont(str(MONO_SANS_FONT_PATH))
ICON_FONT = base.loader.loadFont(str(ICON_FONT_PATH))

FONT_SCALE = 18

# instantiate and reference custom class to set/reset syntax highlighting
# text properties as requested
#
# also set the 'default' style

SYNTAX_COLORS_MANAGER = SyntaxColorsManager(base.setBackgroundColor)
SYNTAX_COLORS_MANAGER.set_style('default')


## title-related operations

def get_window_title():
    return base.win.getProperties().getTitle()

def set_window_title(new_title):

    new_win_props = WindowProperties()
    new_win_props.addProperties(base.win.getProperties())
    new_win_props.setTitle(new_title)
    base.win.requestProperties(new_win_props)

def are_there_unsaved_changes():
    return get_window_title().startswith('*')

def indicate_unsaved_changes():

    title = get_window_title()

    if not title.startswith('*'):
        set_window_title(f"*{title}")

def indicate_saved_changes():

    title = get_window_title()

    if title.startswith('*'):
        set_window_title(title[1:])


## onscreentext used as a slide-in notification widget

_notif_osct = (

    OnscreenText(
        parent=gui_anchor_np,
        text="Status",
        font=MONO_SANS_FONT,
        scale=FONT_SCALE,
        pos=(0, 0), # bottomleft
        fg=(.9, .9, .9, 1.),
        bg=(.1, .1, .1, .85),
        align=TextNode.ALeft,
        mayChange=True,
    )

)

_notif_osct.set_bin('fixed', Layers2D.STATUS_OSCT)

_notif_osct_pm = NodePath2DPosManager(_notif_osct)
_notif_osct_pm = NodePath2DPosManager(_notif_osct)

# bottomright pos when notification is on screen
_bottomright_on_screen = (base.win.getXSize() - 20, -base.win.getYSize() + 100)

# bottomleft pos when notification is out of screen

_bottomleft_out_of_screen = (base.win.getXSize() + 20, -base.win.getYSize() + 100)

def show_slide_in_notification(message):

    _notif_osct.setText(f"Status: {message}")

    _notif_osct_pm.bottomleft = _bottomleft_out_of_screen
    start_pos = _notif_osct.get_pos()

    _notif_osct_pm.bottomright = _bottomright_on_screen
    middle_pos = _notif_osct.get_pos()

    end_pos = start_pos

    seq = (

        Sequence(

            LerpPosInterval(
                _notif_osct,
                .6, # seconds,
                middle_pos,
                startPos=start_pos,
                blendType='easeInOut',
            ),

            Wait(4),

            LerpPosInterval(
                _notif_osct,
                .6, # seconds,
                end_pos,
                startPos=middle_pos,
                blendType='easeInOut',
            ),

        )

    )

    seq.start()

