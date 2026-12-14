"""Facility for managing slide-in notifications."""

### standard library imports

from collections import deque

from functools import partial

from datetime import datetime


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from direct.interval.LerpInterval import LerpPosInterval
from direct.interval.IntervalGlobal import Sequence, Wait, Func

from panda3d.core import TextNode


### local imports

from .p3dsetup import (
    base,
    Layers2D,
    gui_anchor_np,
    MONO_SANS_FONT,
    FONT_SCALE,
)

from .pixel2dnputils.posmgmt import NodePath2DPosManager



_NO_OF_OSCTS = 9

_notifs_anchor_np = (
    gui_anchor_np.attachNewNode("slide-in notifications anchor")
)

_notifs_anchor_np.set_bin('fixed', Layers2D.STATUS_OSCT)


_OSCTS = tuple(

    OnscreenText(
        parent=_notifs_anchor_np,
        text="Status",
        font=MONO_SANS_FONT,
        scale=FONT_SCALE,
        pos=(0, 0), # bottomleft
        fg=(.9, .9, .9, 1.),
        bg=(.1, .1, .1, .85),
        align=TextNode.ALeft,
        mayChange=True,
    )

    for _ in range(_NO_OF_OSCTS)

)

_OSCTS_PMS = tuple(NodePath2DPosManager(_osct) for _osct in _OSCTS)

for _osct in _OSCTS:
    _osct.detachNode()


_SCREEN_BOTTOM = -base.win.getYSize()

_OSCTS_CENTERYS = tuple(
    (_SCREEN_BOTTOM + 100) + (FONT_SCALE*2*i)
    for i, _ in enumerate(_OSCTS)
)

_SCREEN_RIGHT = base.win.getXSize()

_schedule_deque = deque()


def show_slide_in_notification(message):

    timestamp = datetime.now().strftime("%H:%M:%S")
    message_with_time = f"{timestamp} {message}"

    _schedule(message_with_time)

def _schedule(message_with_time):
    
    chosen_osct = None

    for osct, osct_pm, osct_centery in (
        zip(_OSCTS, _OSCTS_PMS, _OSCTS_CENTERYS)
    ):

        if not osct.hasParent():

            chosen_osct = osct
            break

    if chosen_osct is None:

        _schedule_deque.append(message_with_time)
        return

    chosen_osct.setText(message_with_time)

    osct_pm.midleft = (_SCREEN_RIGHT + 10, osct_centery)
    start_pos = chosen_osct.get_pos()

    osct_pm.midright = (_SCREEN_RIGHT - 10, osct_centery)
    middle_pos = chosen_osct.get_pos()

    end_pos = start_pos

    Sequence(

        Func(

            partial(
                _notifs_anchor_np.attachNewNode,
                chosen_osct.node()
            )

        ),

        LerpPosInterval(
            chosen_osct,
            .6, # seconds,
            middle_pos,
            startPos=start_pos,
            blendType='easeInOut',
        ),

        Wait(4),

        LerpPosInterval(
            chosen_osct,
            .6, # seconds,
            end_pos,
            startPos=middle_pos,
            blendType='easeInOut',
        ),

        Func(chosen_osct.detachNode),
        Func(_check_schedule),

    ).start()

def _check_schedule():

    if _schedule_deque:
        _schedule(_schedule_deque.popleft())
