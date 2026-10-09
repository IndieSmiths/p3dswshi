
### standard library import
from random import randint


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker


### local imports

from ..pixel2dutils import (
    NodePath2DPosManager,
    move_leaf_nodes,
    align_relative_to_each_other,
)


class UnitFloatRandomButton:
    """Randomly sets a float n so that 0.0 <= n <= 1.0."""

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        precision=1000,
        ndigits = 4,
        name = '',

    ):
        """Perform setups, store settings.

        Parameters
        ==========

        glsl_line (instance of SingleLine)

            contains data regarding line of GLSL code related to this widget;
            more precisely, with the excerpt of that line that this widget
            stands in for.

        precision (integer >= 1)

            it does - not - represent the number of decimal places of
            the given float (that would be the "ndigits" parameter;

            instead, it represents how many possible values this button can
            generate, which is actually the precision plus one; this is so
            because we actually obtain floats by generating random integers
            with random.randint(0, precision), then dividing the value by
            the precision;

            we do it like that because random.random() does not includes
            1.0 in the possible return values and random.uniform()
            documentation also warns about the possibility of 1.0 not being
            included in the possible results.

        ndigits (integer >= 1)

            number of decimal places for the obtained float; it is passed to
            the parameter of same name of the round() built-in function.

        name (str)
            option name for the widget; if given, it is added as an extra
            label on the widget.
        """

        self.glsl_line = glsl_line
        self.precision = precision
        self.ndigits = ndigits
        self.name = name

        self.value = self.glsl_line.get_value()

        self.build_visuals()

    def build_visuals(self):

        button_anchor = self.button_anchor = (
            self
            .glsl_line.widgets
            .attachNewNode('unit float random button')
        )

        label_texts = (

            [
                "random unit float",
                self.name,
                str(self.value),
            ]

            if self.name

            else [
                "random unit float",
                str(self.value),
            ]

        )

        self.pms = pms = []


        for text in label_texts:

            ost = (

                OnscreenText(
                    parent=button_anchor,
                    text=text,
                    scale=20,
                    pos=(0, -0), # bottomleft
                    fg=(),
                    bg=(),
                    align=TextNode.ALeft,
                )

            )

            pms.append(NodePath2DPosManager(ost))

        ###
        ###

        align_relative_to_each_other(
            pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -5),
        )

    def on_mouse_release(self, mouse_pos):
        """Generate and assign and new value."""

        self.value = (

            round(
                randint(0, self.precision) / self.precision,
                self.ndigits,
            )

        )

        self.glsl_line.set_value(self.value)
