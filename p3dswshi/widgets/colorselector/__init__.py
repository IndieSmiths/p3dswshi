"""Facility for widget to pick color."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker, TextNode


### local imports

from ...p3dsetup import (
    base,
    get_mouse_pos,
    FIXED_WIDTH_FONT,
    SYNTAX_COLORS_MANAGER,
)

from ...pixel2dutils.nodepathpositioning import NodePath2DPosManager
from ...pixel2dutils.cardfromimage import get_pixel2d_card_from_pnmimage

from .hueslider import hue_slider_pnm_image



### module level objects/constants

## needle card: used to generate needles that serve as indicators of
## color value within sliders (they follow the mouse the user drags the
## mouse over one of the sliders)

_needle_card = CardMaker("needle")

_needle_card.setColor(.0, .0, .0, .1)
_needle_card.setFrame(0, 3, -20, 0)


## slider card: used to represent sliders

_slider_card = CardMaker("slider")

_slider_card.setColor(.5, .5, .5, .1)
_slider_card.setFrame(0, 359, -25, 0)

## hue slider
_hue_slider = get_pixel2d_card_from_pnmimage(hue_slider_pnm_image)



### class definition

class ColorSelector:

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        alpha=False,
        name='color selector',

    ):
        """Perform setups, store settings.

        Parameters
        ==========

        glsl_line (instance of SingleLine)

            contains data regarding line of GLSL code related to this widget;
            more precisely, the excerpt of that line that this widget stands in
            for.

        alpha (bool)
            if True, includes elements to control the alpha component.

        name (str)
            optional name for the widget; if not given, a default text is used
            instead.
        """
        self.glsl_line = glsl_line
        self.alpha = alpha
        self.name = name

        self.value = self.glsl_line.get_value()

        self.build_visuals()

    def build_visuals(self):

        np = self.np = (
            self
            .glsl_line
            .widgets_np
            .attachNewNode("color selector")
        )

        self.pms = pms = []

        title_text = self.name if self.name else "color selector"

        title = (

            OnscreenText(
                parent=np,
                text=title_text,
                font=FIXED_WIDTH_FONT,
                scale=20,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        title_pm = NodePath2DPosManager(title)

        pms.append(title_pm)

        ###

        smap = self.slider_map = {}
        nmap = self.needle_map = {}

        left, top = (
            title_pm.left,
            title_pm.bottom - 10,
        )

        for component_key, use_custom_slider in (
            ("hue", True),
            ("lightness", False),
            ("saturation", False),
        ):

            if use_custom_slider:
                slider = np.attachNewNode(_hue_slider.node())

            else:
                slider = np.attachNewNode(_slider_card.generate())

            needle = np.attachNewNode(_needle_card.generate())

            slider_pm = NodePath2DPosManager(slider)
            needle_pm = NodePath2DPosManager(needle)

            smap[component_key] = (slider, slider_pm)
            nmap[component_key] = (needle, needle_pm)

            slider_pm.topleft = (left, top)
            needle_pm.midbottom = slider_pm.center

            pms.extend((slider_pm, needle_pm))

            left, top = (
                slider_pm.left,
                slider_pm.bottom - 10,
            )

        ###
        self.pm = NodePath2DPosManager(self.np)
