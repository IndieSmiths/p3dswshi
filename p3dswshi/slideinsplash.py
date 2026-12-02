
### third-party imports

from direct.gui.OnscreenText import OnscreenText

from direct.interval.LerpInterval import LerpFunctionInterval
from direct.interval.IntervalGlobal import Sequence, Wait, Func

from direct.showbase.PythonUtil import lerp

from panda3d.core import PNMImage, TextNode, Filename, Vec2, Vec3


### local imports

from .config import IMAGES_DIR

from .p3dsetup import (
    base,
    Layers2D,
    gui_anchor_np,
    MONO_SANS_FONT,
    FONT_SCALE,
)

from .appinfo import APP_VERSION_EXPANDED_STRING

from .pixel2dnputils.posmgmt import NodePath2DPosManager
from .pixel2dnputils.visualsmgmt import NodePath2DVisualsManager
from .pixel2dnputils.visualstools import PANEL_BG_NP_GETTER_MAP



def trigger_slide_in_splash():

    np = gui_anchor_np.attachNewNode("splash")
    pm = NodePath2DPosManager(np)

    ##
    bg_anchor_np = np.attachNewNode("bg anchor")

    ###

    fg_anchor_np = np.attachNewNode("fg anchor")
    fg_anchor_pm = NodePath2DPosManager(fg_anchor_np)

    ##

    (
        swshi_logo_np,
        no_ai_logo_np,

    ) = (

        NodePath2DVisualsManager(
            Filename(IMAGES_DIR / filename)
        ).get_new_nodepath()

        for filename in ('swshi_logo.png', 'no_ai_logo.png')
    )

    fg_anchor_np.attachNewNode(swshi_logo_np.node())
    swshi_logo_pm = NodePath2DPosManager(swshi_logo_np)

    fg_anchor_np.attachNewNode(no_ai_logo_np.node())
    no_ai_logo_pm = NodePath2DPosManager(no_ai_logo_np)

    ##

    title_osct = (

        OnscreenText(
            parent=fg_anchor_np,
            text="Swshi (p3dswshi)",
            font=MONO_SANS_FONT,
            scale=30,
            pos=(0, 0), # bottomleft
            fg=(.1, .1, .1, 1.),
            align=TextNode.ALeft,
            mayChange=True,
        )

    )

    title_osct_pm = NodePath2DPosManager(title_osct)

    ##

    version_osct = (

        OnscreenText(
            parent=fg_anchor_np,
            text=f"v{APP_VERSION_EXPANDED_STRING}",
            font=MONO_SANS_FONT,
            scale=FONT_SCALE,
            pos=(0, 0), # bottomleft
            fg=(.1, .1, .1, 1.),
            align=TextNode.ALeft,
            mayChange=True,
        )

    )

    version_osct_pm = NodePath2DPosManager(version_osct)

    ###
    github_url_osct = (

        OnscreenText(
            parent=fg_anchor_np,
            text="https://github.com/IndieSmiths/p3dswshi",
            font=MONO_SANS_FONT,
            scale=FONT_SCALE,
            pos=(0, 0), # bottomleft
            fg=(.1, .1, .1, 1.),
            align=TextNode.ALeft,
            mayChange=True,
        )

    )

    github_url_osct_pm = NodePath2DPosManager(github_url_osct)

    ##

    title_osct_pm.topleft = (
        swshi_logo_pm.right + 10,
        swshi_logo_pm.top - 5,
    )

    version_osct_pm.topleft = (
        title_osct_pm.left,
        title_osct_pm.bottom - 10,
    )

    github_url_osct_pm.topleft = (
        version_osct_pm.left,
        version_osct_pm.bottom - 10,
    )

    ##

    no_ai_logo_pm.topleft = (
        github_url_osct_pm.left,
        github_url_osct_pm.bottom - 10,
    )

    ##

    width, height = fg_anchor_pm.size

    width = round(width)
    height = round(height)

    width += 20
    height += 20
    color = (.9, .9, .9)

    body_np = PANEL_BG_NP_GETTER_MAP[(width, height, color)]()
    bg_anchor_np.attachNewNode(body_np.node())

    body_pm = NodePath2DPosManager(body_np)

    body_pm.center = fg_anchor_pm.center

    ##

    right = base.win.getXSize() - 20

    pm.bottomright = (right, 20)
    top_a = pm.top

    pm.topright = (right, -40)
    top_b = pm.top

    pm.bottomright = (right, 20)

    def lerp_pm_pos(t):
        pm.top = lerp(top_a, top_b, t)

    ###

    Sequence(

        LerpFunctionInterval(
            lerp_pm_pos,
            fromData=0.,
            toData=1.,
            duration=1.6, # seconds,
            blendType='easeInOut',
        ),

        Wait(4),

        LerpFunctionInterval(
            lerp_pm_pos,
            fromData=1.,
            toData=0.,
            duration=1.6, # seconds,
            blendType='easeInOut',
        ),

        Func(np.removeNode),

    ).start()

