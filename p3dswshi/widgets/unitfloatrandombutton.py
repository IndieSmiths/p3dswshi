"""Facility for widget that sets a random unit float number."""

### standard library import
from random import randint


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..p3dsetup import (
    base,
    get_mouse_pos,
    FIXED_WIDTH_FONT,
    ICON_FONT,
    NAME_TO_ICON_CHAR_MAP,
    SYNTAX_COLORS_MANAGER,
    FONT_SCALE,
)

from ..pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)



class UnitFloatRandomButton:
    """Randomly sets a float n so that 0.0 <= n <= 1.0."""

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        value_range=1000,
        ndigits=4,
        name='unit float',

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

            we use this measure because we actually obtain floats by generating
            random integers with random.randint(0, value_range), then dividing
            the value by the value_range;

            we do it like that because random.random() does not includes
            1.0 in the possible return values and random.uniform()
            documentation also warns about the possibility of 1.0 not being
            included in the possible results.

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
            .attachNewNode('unit float random button')
        )

        self.pms = pms = []

        title_text = self.name if self.name else "unit float"

        title = (

            OnscreenText(
                parent=np,
                text=title_text,
                font=FIXED_WIDTH_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        title_pm = NodePath2DPosManager(title)

        pms.append(NodePath2DPosManager(title))

        random_button_np = self.random_button_np = (
            np.attachNewNode('button visual')
        )

        for fg, bg in (

            # normal visual

            (
                (1., 1., 1., 1.),
                (1., 0., 0., 1.),
            ),

            # pressed visual

            (
                (1., 1., 1., 1.),
                (.5, 0., 0., 1.),
            ),

        ):

            OnscreenText(
                parent=random_button_np,
                text="RANDOM",
                font=FIXED_WIDTH_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=fg,
                bg=bg,
                align=TextNode.ALeft,
                mayChange=True,
            )

        random_button_np.children[1].hide()

        pms.append(NodePath2DPosManager(random_button_np))
        self.random_button_pm = pms[-1]

        ###

        value_osct = self.value_osct = (

            OnscreenText(
                parent=np,
                text=SYNTAX_COLORS_MANAGER.wrap_float(str(self.value)),
                font=FIXED_WIDTH_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        pms.append(NodePath2DPosManager(value_osct))

        ###

        align_relative_to_each_other(
            pms,
            retrieve_pos_from='midright',
            assign_pos_to='midleft',
            offset_pos_by=(5, 0),
        )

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
            self.pm.left - 10,
            title_pm.bottom,
        )

        pms.append(arrow_pm)


    def on_mouse_click(self, mouse_pos):

        if self.random_button_pm.collidepoint(*mouse_pos):

            children = self.random_button_np.children

            children[0].hide()
            children[1].show()

            base.taskMgr.add(self.watch_mouse, "Watch mouse (random button)")

    def watch_mouse(self, task):

        children = self.random_button_np.children

        ### if mouse is out of screen, task is done
        ###
        ### we just revert the random button to the normal visual
        ### before being done with the task

        if (mouse_pos := get_mouse_pos()) is None:

            children[0].show()
            children[1].hide()

            return task.done

        ### if mouse does not collide with button, the task is done
        ###
        ### we revert the button to the normal visual

        if not self.random_button_pm.collidepoint(*mouse_pos):

            children[0].show()
            children[1].hide()

            return task.done

        ### otherwise, the task goes on
        return task.cont

    def on_mouse_release(self, mouse_pos):
        """Generate and assign and new value."""

        if self.random_button_pm.collidepoint(*mouse_pos):

            children = self.random_button_np.children

            ### if button isn't pressed, return
            ### (we must only execute this button on release
            ### if it is pressed)

            if children[1].isHidden():
                return

            ### otherwise, no need to return
            ###
            ### just revert the button to its normal visual
            ### and execute rest of method

            else:

                children[0].show()
                children[1].hide()

            ###

            value = (

                round(
                    randint(0, self.value_range) / self.value_range,
                    self.ndigits,
                )

            )

            self.value = value

            new_text = SYNTAX_COLORS_MANAGER.wrap_float(str(value))

            self.value_osct.setText(new_text)

            self.glsl_line.set_slice_text(new_text)

