
### third-party imports

from direct.gui.OnscreenText import OnscreenText

from direct.interval.LerpInterval import LerpPosInterval
from direct.interval.IntervalGlobal import Sequence, Wait, Func

from panda3d.core import PNMImage, TextNode


### local imports

from .p3dsetup import (
    base,
    Layers2D,
    gui_anchor_np,
    MONO_SANS_FONT,
    FONT_SCALE,
)

from .pixel2dnputils.posmgmt import NodePath2DPosManager
from .pixel2dnputils.visualsmgmt import NodePath2DVisualsManager



def trigger_slide_in_splash():

    splash_np = gui_anchor_np.attachNewNode("splash")

    title_osct = (

        OnscreenText(
            parent=splash_np,
            text="Swshi (p3dswshi)",
            font=MONO_SANS_FONT,
            scale=FONT_SCALE,
            pos=(0, 0), # bottomleft
            fg=(.9, .9, .9, 1.),
            bg=(.1, .1, .1, .85),
            align=TextNode.ALeft,
            mayChange=True,
        )

    )

    version_osct = (

        OnscreenText(
            parent=splash_np,
            text="",
            font=MONO_SANS_FONT,
            scale=FONT_SCALE,
            pos=(0, 0), # bottomleft
            fg=(.9, .9, .9, 1.),
            bg=(.1, .1, .1, .85),
            align=TextNode.ALeft,
            mayChange=True,
        )

    )
