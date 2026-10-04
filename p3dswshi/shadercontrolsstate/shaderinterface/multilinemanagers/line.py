"""Facility for single line container/manager."""

### standard library imports
from itertools import chain, count, takewhile


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ....p3dsetup import FIXED_WIDTH_FONT, SYNTAX_COLORS_MANAGER

from ....config import REFS

from ....our3rdlibs.pixel2dutils import (
    NodePath2DPosManager,
    move_leaf_nodes,
    align_relative_to_each_other,
)



SPACE_OR_TAB = frozenset(' \t')

is_space_or_tab = lambda c: c in SPACE_OR_TAB

def remove_highlighting(text):

    text = text.replace('\2', '')

    while '\1' in text:

        istart = text.index('\1')
        iend = text.index('\1', istart+1)

        text = text[:istart] + text[iend+1:]

    return text


class SingleLine:
    """Container/manager for single line of text measured in pixels."""

    _char_width_map = {}

    def __init__(self, swshi, parent, line_info, scale):
        """Instantiate, setup and store OnscreenText object.

        Parameters
        ==========

        swshi (StandinWidgetsShaderInterface instance)
            manager of this line instance;
        parent (NodePath instance)
            nodepath to use as parent to the OnscreenText instance
            representing this line.
        line_info (string)
            initial text used.
        scale (number)
            scale for direct.gui.OnscreenText.OnscreenText constructor.
        """

        self.swshi = swshi
        self.scale = scale

        self.char_width = self.get_char_width()
        self.tab_width = self.char_width * 4

        get_onscreen_text = self.get_onscreen_text

        if isinstance(line_info, str):

            text_for_osct = line_info if line_info.strip() else '|'

            self.content = (

                get_onscreen_text(
                    text_for_osct,
                    mayChange=False,
                    parent=parent,
                )

            )

            text = self.text = line_info

            if not text.strip():
                self.content.hide()

        elif isinstance(line_info, tuple):

            (

                text_slices,
                standin_slice_index,
                standin_widget_name,
                sw_kwargs,

            ) = line_info

            self.text_slices = text_slices
            self.standin_slice_index = standin_slice_index

            content_anchor = self.content = parent.attachNewNode('content')

            for index, text_slice in enumerate(text_slices):

                mayChange = True if index == standin_slice_index else False

                get_onscreen_text(
                    text_slice,
                    mayChange=mayChange,
                    parent=content_anchor,
                )

            self.content_pms = [
                NodePath2DPosManager(child)
                for child in content_anchor.children
            ]

            align_relative_to_each_other(
                self.content_pms,
                retrieve_pos_from='topright',
                assign_pos_to='topleft',
                offset_pos_by=(4, 0),
            )

        self.pm = NodePath2DPosManager(self.content)

    def get_char_width(self):

        cwm = self._char_width_map
        key = (FIXED_WIDTH_FONT, self.scale)

        if key not in cwm:

            one_underline_osct = self.get_onscreen_text('_')
            two_underline_osct = self.get_onscreen_text('__')

            one_under_pm = NodePath2DPosManager(one_underline_osct)
            two_under_pm = NodePath2DPosManager(two_underline_osct)

            width_of_one = one_under_pm.width
            width_of_two = two_under_pm.width

            one_underline_osct.destroy()
            two_underline_osct.destroy()

            for pm, np in (
                (one_under_pm, one_underline_osct),
                (two_under_pm, two_underline_osct),
            ):

                pm.delete_references()
                np.destroy()

            cwm[key] = width_of_two - width_of_one

        return cwm[key]


    def get_onscreen_text(self, text, mayChange=False, parent=None):

        osct = (

            OnscreenText(
                parent=parent,
                text=text,
                font=FIXED_WIDTH_FONT,
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                #shadowOffset=(.09,.09),
                #shadow=(.2,.2,.2,1.),
                scale=self.scale,
                pos=(0, -0), # bottomleft
                align=TextNode.ALeft,
                mayChange=mayChange,
            )

        )

        if parent is None:
            osct.detachNode()

        return osct

    def check_indentation(self):

        if isinstance(self.content, OnscreenText):

            t = self.text

            if t.lstrip() != t:

                cw = self.char_width
                tw = self.tab_width

                delta_x = sum(
                    cw if c == ' ' else tw
                    for c in takewhile(is_space_or_tab, t)
                )

                move_leaf_nodes(self.content, delta_x, 0)

            return

        cw = self.char_width
        tw = self.tab_width

        offset_sum = 0

        for text_slice, child in zip(self.text_slices, self.content.children):

            offset_sum += sum(
                cw if c == ' ' else tw
                for c in takewhile(is_space_or_tab, text_slice)
            )

            if offset_sum:
                move_leaf_nodes(child, offset_sum, 0)

class MultilineComment:

    def __init__(self, swshi, parent, lines_info, scale):
        """Instantiate, setup and store OnscreenText object.

        Parameters
        ==========

        swshi (StandinWidgetsShaderInterface instance)
            manager of this multiline content instance;
        parent (NodePath instance)
            use as parent to the single line instances representing this
            multiline comment.
        lines_info (string)
            initial text used.
        scale (number)
            scale for direct.gui.OnscreenText.OnscreenText constructor.
        """
        self.swshi = swshi

        ### nodepath representing this object
        self.np = parent.attachNewNode('multiline_comment')

        ### helper object to position this node hierarchy when needed
        self.pm = NodePath2DPosManager(self.np)

        ###

        range_obj, lines = lines_info

        self.lines = [

            SingleLine(swshi, self.np, line_info=line, scale=scale)

            for line in lines

        ]

        lines_pms = self.lines_pms = [line.pm for line in self.lines]

        align_relative_to_each_other(
            lines_pms,
            retrieve_pos_from='topleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -1),
        )

        self.collapsed = True

    def expand(self):

        topleft_range = self.lines[0].pm.height + 10
        
        lines_pms = self.lines_pms

        return (

            align_relative_to_each_other(
                lines_pms,
                retrieve_pos_from='topleft',
                assign_pos_to='topleft',
                offset_pos_by=(0, -delta_y),
            )

            for delta_y in range(int(topleft_range))

        )

#        align_relative_to_each_other(
#            self.lines_pms,
#            retrieve_pos_from='bottomleft',
#            assign_pos_to='topleft',
#            offset_pos_by=(0, -10),
#        )

    def collapse(self):

        topleft_range = self.lines[0].pm.height + 10
        
        lines_pms = self.lines_pms

        return (

            align_relative_to_each_other(
                lines_pms,
                retrieve_pos_from='topleft',
                assign_pos_to='topleft',
                offset_pos_by=(0, -delta_y),
            )

            for delta_y in reversed(range(int(topleft_range)))

        )

    def check_indentation(self):

        for line in self.lines:
            line.check_indentation()

    def on_mouse_release(self, mouse_pos):

        if self.collapsed:
            iterator = self.expand()

        else:
            iterator = self.collapse()

        self.collapsed = not self.collapsed

        ui_animator = REFS.states.ui_animator

        realign = self.swshi.realign

        ui_animator.set_animation(

            chain(

                zip(

                    iterator,

                    (
                        realign()
                        for i in count()
                    ),

                ),

                (realign() for _ in range(1)),
            ),


            REFS.state,

        )

        REFS.state = ui_animator
