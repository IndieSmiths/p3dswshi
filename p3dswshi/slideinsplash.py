
### standard library import
from functools import partial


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



class SlideInSplash:

    def __init__(self):

        self.showing = False

        np = self.np = gui_anchor_np.attachNewNode("splash")
        np.detachNode()

        pm = self.pm = NodePath2DPosManager(np)

        ##
        bg_anchor_np = np.attachNewNode("bg anchor")

        ###

        fg_anchor_np = np.attachNewNode("fg anchor")
        fg_anchor_pm = NodePath2DPosManager(fg_anchor_np)

        ##

        (
            swshi_logo_np,
            indie_smiths_logo_np,
            kennedy_logo_np,
            no_ai_icon_np,

        ) = images_nps = tuple(

            NodePath2DVisualsManager(
                Filename.from_os_specific(str(IMAGES_DIR / filename))
            ).get_new_nodepath()

            for filename in (
                'swshi_logo.png',
                'indie_smiths_logo.png',
                'kennedy_logo.png',
                'no_ai_icon.png',
            )
        )

        for image_np in images_nps:
            fg_anchor_np.attachNewNode(image_np.node())

        (

            swshi_logo_pm,
            indie_smiths_logo_pm,
            kennedy_logo_pm,
            no_ai_icon_pm,

        ) = images_pms = tuple(

            NodePath2DPosManager(image_np)
            for image_np in images_nps
            
        )

        ##

        title_osct = (

            OnscreenText(
                parent=fg_anchor_np,
                text="swshi (p3dswshi)",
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
            swshi_logo_pm.right + 15,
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

        left, top = github_url_osct_pm.bottomleft
        top += -10

        for image_pm, accompanying_text in (
            (indie_smiths_logo_pm, "https://indiesmiths.com"),
            (kennedy_logo_pm, "https://kennedyrichard.com"),
            (no_ai_icon_pm, "No genAI/LLMs used"),
        ):

            image_pm.topleft = (left, top)

            osct = (
                OnscreenText(
                    parent=fg_anchor_np,
                    text=accompanying_text,
                    font=MONO_SANS_FONT,
                    scale=FONT_SCALE,
                    pos=(0, 0), # bottomleft
                    fg=(.1, .1, .1, 1.),
                    align=TextNode.ALeft,
                    mayChange=True,
                )
            )

            osct_pm = NodePath2DPosManager(osct)

            osct_pm.midleft = (
                image_pm.right + 10,
                image_pm.centery,
            )

            top = image_pm.bottom - 5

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
        self.top_a = pm.top

        pm.topright = (right, -40)
        self.top_b = pm.top

        pm.bottomright = (right, 20)

        self.seq = (

            Sequence(

                LerpFunctionInterval(
                    self.lerp_pm_pos,
                    fromData=0.,
                    toData=1.,
                    duration=1.6, # seconds,
                    blendType='easeInOut',
                ),

                Wait(4),

                LerpFunctionInterval(
                    self.lerp_pm_pos,
                    fromData=1.,
                    toData=0.,
                    duration=1.6, # seconds,
                    blendType='easeInOut',
                ),

                Func(np.detachNode),
                Func(partial(setattr, self, 'showing', False)),

            )
        )

    def show(self):

        if self.showing:
            return

        self.showing = True

        gui_anchor_np.attachNewNode(self.np.node())

        self.seq.start()

    def lerp_pm_pos(self, t):
        self.pm.top = lerp(self.top_a, self.top_b, t)

slide_in_splash = SlideInSplash()
