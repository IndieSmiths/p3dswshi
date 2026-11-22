"""Facility for widget to pick a unit float value from a slider."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import (
    CardMaker,
    PNMImage,
    TextNode,
    GeomNode,
    LVecBase4f,
)


### local imports

from ..p3dsetup import (
    base,
    get_mouse_pos,
    MONO_SANS_FONT,
    ICON_FONT,
    NAME_TO_ICON_CHAR_MAP,
    SYNTAX_COLORS_MANAGER,
    FONT_SCALE,
)

from ..pixel2dnputils.visualsmgmt import NodePath2DVisualsManager
from ..pixel2dnputils.visualstools import draw_border

from ..pixel2dnputils.posmgmt import NodePath2DPosManager

from ..ourstdlibs.factorydict import FactoryDict



### module level objects/constants

_cm = CardMaker("unit float slider card maker")

_cm.setFrame(0, 7, -7, 7)

_indicator_geom = _cm.generate().modifyGeom(0)


HEIGHT = 32
LEFT_PADDING_OUTER = 80
LEFT_PADDING_INNER = 20
RIGHT_PADDING_OUTER = 80
RIGHT_PADDING_INNER = 20
BORDER_WIDTH = 1


def _value_range_to_nodepath_maker(value_range):

    ### make actual slider

    thin_height = 3

    thin_line_img = PNMImage(value_range, thin_height)
    thin_line_img.fill(.6)

    width = (
        LEFT_PADDING_INNER
        + value_range
        + RIGHT_PADDING_INNER
        + (BORDER_WIDTH * 2)
    )

    img = PNMImage(width, HEIGHT)
    img.alphaFill(1.)
    img.fill(.9)

    x_to = LEFT_PADDING_INNER + BORDER_WIDTH
    y_to = (HEIGHT // 2) - (thin_height // 2)

    x_from = 0
    y_from = 0

    img.copySubImage(thin_line_img, x_to, y_to, x_from, y_from)

    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    bottom_padding = top_padding = 0

    img.expandBorder(
        LEFT_PADDING_OUTER,
        RIGHT_PADDING_OUTER,
        bottom_padding,
        top_padding,
        LVecBase4f(0.)
    )

    ###
    return NodePath2DVisualsManager(img)


SLIDER_VISUALS_MANAGER_MAP = FactoryDict(_value_range_to_nodepath_maker)


### class definition

class UnitFloatSlider:

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        value_range=200,
        ndigits=4,
        name='unit float slider',

    ):
        """Perform setups, store settings.

        Parameters
        ==========

        glsl_line (instance of SingleLine)

            contains data regarding line of GLSL code related to this widget;
            more precisely, the excerpt of that line that this widget stands in
            for.

        value_range (integer >= 1)

            it represents how many equal steps are needed for 0.0 to reach
            1.0;

            for instance, if only one step is needed (value_range=1), then
            the only values possible are 0.0 and 1.0, because we can only
            take 1 step from 0.0 to reach 1.0; if value_range=10, though,
            there are 10 steps, so possible values are 0.0, 0.1, 0.2 and so
            on until 1.0;

            the actual width of the widget is determined by this number,
            plus some horizonal padding added to it.

        ndigits (integer >= 1)

            number of decimal places for the obtained float; it is passed to
            the parameter of same name of the round() built-in function.

        name (str)
            optional name for the widget; if not given, a default text is used
            instead.
        """
        self.glsl_line = glsl_line

        self.value_range = value_range
        self.ndigits = ndigits

        self.name = name

        self.is_tracking_mouse = False

        self.value = (

            float(

                SYNTAX_COLORS_MANAGER
                .remove_highlighting(self.glsl_line.get_slice_text())

            )

        )

        self.build_visuals()

    def build_visuals(self):

        np = self.np = (
            self
            .glsl_line
            .widgets_np
            .attachNewNode("unit float slider")
        )

        self.pms = pms = []

        title_text = self.name if self.name else "unit float slider"

        title = (

            OnscreenText(
                parent=np,
                text=title_text,
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        title_pm = NodePath2DPosManager(title)

        ###

        np_vis_manager = SLIDER_VISUALS_MANAGER_MAP[self.value_range]

        slider_np = np_vis_manager.attach_new_node_to_parent(np)

        slider_pm = self.slider_pm = NodePath2DPosManager(slider_np)

        slider_pm.topleft = (
            title_pm.left,
            title_pm.bottom - 10,
        )

        cls_name = self.__class__.__name__

        indi_geom = GeomNode(f"{cls_name}.indicator_geom")
        indi_geom.addGeom(_indicator_geom)

        indi_np = np.attachNewNode(indi_geom)
        indi_pm = self.indi_pm = NodePath2DPosManager(indi_np)

        indi_pm.center = (

            (
                slider_pm.left
                + LEFT_PADDING_OUTER
                + LEFT_PADDING_INNER
                + BORDER_WIDTH
            ),

            slider_pm.centery,

        )

        indi_np.setColor(.2, .2, .2, 1.)

        value_osct = self.value_osct = (

            OnscreenText(
                parent=np,
                text=SYNTAX_COLORS_MANAGER.wrap_float(str(self.value)),
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        value_osct_pm = NodePath2DPosManager(value_osct)

        value_osct_pm.midleft = (
            slider_pm.right - RIGHT_PADDING_OUTER + 10,
            slider_pm.centery,
        )

        pms.extend((

            title_pm,
            slider_pm,
            indi_pm,
            value_osct_pm,

        ))

        ###
        self.update_slider_with_value()

        ###
        self.pm = NodePath2DPosManager(self.np)

        ###

        arrow = (

            OnscreenText(
                parent=np,
                text=NAME_TO_ICON_CHAR_MAP['arrow-up'],
                font=ICON_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        arrow_pm = NodePath2DPosManager(arrow)

        arrow_pm.bottomright = (
            title_pm.left - 10,
            title_pm.bottom,
        )

        pms.append(arrow_pm)

    def on_mouse_click(self, mouse_pos):

        if self.slider_pm.collidepoint(*mouse_pos):

            self.is_tracking_mouse = True

            base.taskMgr.add(
                self.watch_mouse_on_slider,
                "Watch mouse on slider (unit float slider)",
            )
        

    def watch_mouse_on_slider(self, task):

        ### if not tracking the mouse anymore, task is done

        if not self.is_tracking_mouse:
            return task.done

        ### if mouse is out of screen, task is done
        ###
        ### disable flag before removing task

        if (mouse_pos := get_mouse_pos()) is None:

            self.is_tracking_mouse = False
            return task.done

        ### if mouse does not collide with the slider, the task is done;
        ###
        ### disable flag before removing task

        if not self.slider_pm.collidepoint(*mouse_pos):

            self.is_tracking_mouse = False
            return task.done

        ### otherwise, we update the value based on mouse position
        ### and the task goes on

        self.update_value(mouse_pos[0])

        return task.cont

    def update_value(self, mouse_x):

        slider_pm = self.slider_pm

        left_boundary = (
            slider_pm.left
            + LEFT_PADDING_OUTER
            + LEFT_PADDING_INNER
            + BORDER_WIDTH
        )

        right_boundary = (
            slider_pm.right
            - (
                RIGHT_PADDING_OUTER
                + RIGHT_PADDING_INNER
                + BORDER_WIDTH
            )
        )

        indi_pm = self.indi_pm

        if mouse_x <= left_boundary:

            value = 0.

            indi_pm.centerx = left_boundary

        elif mouse_x >= right_boundary:

            value = 1.

            indi_pm.centerx = right_boundary

        else:

            value = (mouse_x - left_boundary) / self.value_range

            indi_pm.centerx = mouse_x


        value = round(value, self.ndigits)

        if value != self.value:

            self.value = value

            new_text = SYNTAX_COLORS_MANAGER.wrap_float(str(value))

            self.value_osct.setText(new_text)

            self.glsl_line.set_slice_text(new_text)

    def on_mouse_release(self, mouse_pos):
        self.is_tracking_mouse = False

    def update_slider_with_value(self):

        value = self.value

        left_boundary = (
            self.slider_pm.left
            + LEFT_PADDING_OUTER
            + LEFT_PADDING_INNER
            + BORDER_WIDTH
        )

        offset = round(value * self.value_range)

        x = left_boundary + offset

        self.indi_pm.centerx = x

        self.value_osct.setText(
            SYNTAX_COLORS_MANAGER.wrap_float(str(self.value))
        )

