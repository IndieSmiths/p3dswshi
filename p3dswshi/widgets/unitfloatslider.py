"""Facility for widget to pick a unit float value from a slider."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker, TextNode, GeomNode


### local imports

from ..p3dsetup import (
    base,
    get_mouse_pos,
    FIXED_WIDTH_FONT,
    SYNTAX_COLORS_MANAGER,
)

from ..pixel2dutils.nodepathpositioning import NodePath2DPosManager

from ..factorydict import FactoryDict



### module level objects/constants

_cm = CardMaker("unit float slider card maker")

_cm.setFrame(0, 7, -7, 0)


_indicator_geom = _cm.generate().modifyGeom(0)


def _get_geoms(value_range):

    _cm.setFrame(0, value_range+1, -3, 0)

    inner_geom = _cm.generate().modifyGeom(0)

    _cm.setFrame(0, value_range+41, -25, 0)

    outer_geom = _cm.generate().modifyGeom(0)

    return outer_geom, inner_geom

_VALUE_RANGE_TO_GEOMS_MAP = FactoryDict(_get_geoms)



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
                .remove_highlighting(self.glsl_line.get_value())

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
                font=FIXED_WIDTH_FONT,
                scale=20,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        title_pm = NodePath2DPosManager(title)

        ###

        outer_geom, inner_geom = _VALUE_RANGE_TO_GEOMS_MAP[self.value_range]

        cls_name = self.__class__.__name__

        onode = GeomNode(f"{cls_name}.outer_geom")
        onode.addGeom(outer_geom)

        inode = GeomNode(f"{cls_name}.inner_geom")
        inode.addGeom(inner_geom)

        onode_np = np.attachNewNode(onode)
        onode_pm = self.onode_pm = NodePath2DPosManager(onode_np)

        onode_pm.topleft = (
            title_pm.left,
            title_pm.bottom - 10,
        )

        inode_np = np.attachNewNode(inode)
        inode_pm = NodePath2DPosManager(inode_np)

        inode_pm.center = onode_pm.center

        indi_geom = GeomNode(f"{cls_name}.indicator_geom")
        indi_geom.addGeom(_indicator_geom)

        indi_np = np.attachNewNode(indi_geom)
        indi_pm = self.indi_pm = NodePath2DPosManager(indi_np)

        indi_pm.center = (
            inode_pm.left,
            inode_pm.centery,
        )

        onode_np.setColor(.9, .9, .9, 1.)
        inode_np.setColor(.6, .6, .6, 1.)
        indi_np.setColor(.2, .2, .2, 1.)

        value_osct = self.value_osct = (

            OnscreenText(
                parent=np,
                text=SYNTAX_COLORS_MANAGER.wrap_float(str(self.value)),
                font=FIXED_WIDTH_FONT,
                scale=20,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        value_osct_pm = NodePath2DPosManager(value_osct)

        value_osct_pm.midleft = (
            onode_pm.right + 10,
            onode_pm.centery,
        )

        pms.extend((

            title_pm,
            onode_pm,
            inode_pm,
            indi_pm,
            value_osct_pm,

        ))

        ###
        self.update_slider_with_value()

        ###
        self.pm = NodePath2DPosManager(self.np)

    def on_mouse_click(self, mouse_pos):

        if self.onode_pm.collidepoint(*mouse_pos):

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

        if not self.onode_pm.collidepoint(*mouse_pos):

            self.is_tracking_mouse = False
            return task.done

        ### otherwise, we update the value based on mouse position
        ### and the task goes on

        self.update_value(mouse_pos[0])

        return task.cont

    def update_value(self, mouse_x):

        onode_pm = self.onode_pm

        left_boundary = onode_pm.left + 21
        right_boundary = onode_pm.right - 21

        indi_pm = self.indi_pm

        if mouse_x <= left_boundary:

            value = 0.

            indi_pm.center = (
                left_boundary,
                onode_pm.centery,
            )

        elif mouse_x >= right_boundary:

            value = 1.

            indi_pm.center = (
                right_boundary,
                onode_pm.centery,
            )

        else:

            value = (mouse_x - left_boundary) / self.value_range

            indi_pm.center = (
                mouse_x,
                onode_pm.centery,
            )


        value = round(value, self.ndigits)

        if value != self.value:

            self.value = value

            new_text = SYNTAX_COLORS_MANAGER.wrap_float(str(value))
            self.value_osct.setText(new_text)

            self.glsl_line.set_value(self.value)

    def on_mouse_release(self, mouse_pos):
        self.is_tracking_mouse = False

    def update_slider_with_value(self):

        value = self.value

        left_boundary = self.onode_pm.left + 21
        offset = round(value * self.value_range)

        x = left_boundary + offset

        self.indi_pm.center = (
            x,
            self.onode_pm.centery,
        )

        self.value_osct.setText(
            SYNTAX_COLORS_MANAGER.wrap_float(str(self.value))
        )

