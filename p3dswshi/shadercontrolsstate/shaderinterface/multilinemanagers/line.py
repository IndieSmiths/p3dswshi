"""Facility for single line container/manager."""

### standard library imports
from itertools import chain, islice, takewhile


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from direct.interval.LerpInterval import LerpPosInterval
from direct.interval.IntervalGlobal import Parallel

from panda3d.core import TextNode


### local imports

from ....p3dsetup import (
    base,
    get_mouse_pos,
    MONO_SANS_FONT,
    ICON_FONT,
    NAME_TO_ICON_CHAR_MAP,
    SYNTAX_COLORS_MANAGER,
    FONT_SCALE,
    indicate_unsaved_changes,
)

from ....config import REFS

from ....pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    yield_leaf_nodes,
    move_leaf_nodes,
    align_relative_to_each_other,
)
from ....pixel2dnputils.visualstools import PANEL_BG_NP_GETTER_MAP

from ....widgets.unitfloatslider import UnitFloatSlider
from ....widgets.colorselector import ColorSelector
from ....widgets.intfloatentry import IntFloatEntry



SPACE_OR_TAB = frozenset(' \t')

is_space_or_tab = lambda c: c in SPACE_OR_TAB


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

        self.pressed = False

        ###

        get_onscreen_text = self.get_onscreen_text

        max_digits = swshi.glsl_info.max_lineno_digits

        if isinstance(line_info, int):

            line_index = line_info

            lineno = str(line_index+1).rjust(max_digits, '0')

            self.np = (

                get_onscreen_text(
                    lineno,
                    mayChange=False,
                    parent=parent,
                )

            )

            self.text = ''

        else:

            length = len(line_info)

            if length == 2:

                line_index, line_text = line_info

                lineno = str(line_index+1).rjust(max_digits, '0')
                text_for_osct = f'{lineno} {line_text}'

                self.np = (

                    get_onscreen_text(
                        text_for_osct,
                        mayChange=False,
                        parent=parent,
                    )

                )

                self.text = line_text

            elif length == 3:

                line_index, line_text, error_message = line_info

                self.text = line_text
                self.error_message = error_message

                ##
                self.np = parent.attachNewNode("content")
                ##

                click_me_message = (
                    "Malformed swshi directive (click for extra info)"
                )

                self.build_with_error_message(
                    line_index,
                    max_digits,
                    click_me_message=click_me_message,
                )


            elif length == 5:

                (

                    line_index,
                    text_slices,
                    standin_slice_index,
                    standin_widget_name,
                    standin_widget_kwargs,

                ) = line_info

                self.text = ''.join(text_slices)

                ###

                self.np = parent.attachNewNode('content')
                self.widgets_np = self.np.attachNewNode('widgets')

                ###

                slices_np = self.slices_np = self.np.attachNewNode('text slices')
                slice_pms = self.slice_pms = []

                ###

                lineno = str(line_index+1).rjust(max_digits, '0')
                text_slices.insert(0, f"{lineno}")
                text_slices[1] = " " + text_slices[1]

                standin_slice_index += 1

                ###

                self.text_slices = text_slices

                self.standin_slice_index = standin_slice_index

                for index, text_slice in enumerate(text_slices):

                    mayChange = True if index == standin_slice_index else False

                    osct = (

                        get_onscreen_text(
                            text_slice,
                            mayChange=mayChange,
                            parent=slices_np,
                        )

                    )

                    osct_pm = NodePath2DPosManager(osct)

                    slice_pms.append(osct_pm)

                    if index == standin_slice_index:

                        self.value_osct = osct
                        self.value_osct_pm = osct_pm

                align_relative_to_each_other(
                    self.slice_pms,
                    retrieve_pos_from='topright',
                    assign_pos_to='topleft',
                    offset_pos_by=(4, 0),
                )

                try:

                    if standin_widget_name == 'rgb':

                        self.widget = (

                            ColorSelector(
                                glsl_line=self,
                                **standin_widget_kwargs,
                            )

                        )

                    elif standin_widget_name == 'unit float slider':

                        self.widget = (

                            UnitFloatSlider(
                                glsl_line=self,
                                **standin_widget_kwargs,
                            )

                        )

                    elif standin_widget_name == 'int float entry':

                        self.widget = (

                            IntFloatEntry(
                                glsl_line=self,
                                **standin_widget_kwargs,
                            )

                        )

                    else:

                        raise ValueError(
                            "widget name not listed among if/elif blocks:"
                            f" {standin_widget_name}"
                        )

                except Exception as err:

                    self.widgets_np.removeNode()
                    self.slices_np.removeNode()
                    del self.text_slices

                    err_type_name = type(err).__name__
                    err_str = str(err)

                    self.error_message = f"{err_type_name}: {err_str}"

                    click_me_message = (
                        "Error when instantiating widget"
                        " (click for extra info)"
                    )

                    self.build_with_error_message(
                        line_index,
                        max_digits,
                        click_me_message=click_me_message,
                    )


        self.pm = NodePath2DPosManager(self.np)

    def build_with_error_message(
        self,
        line_index,
        max_digits,
        click_me_message,
    ):

        lineno = str(line_index+1).rjust(max_digits, '0')
        text_for_osct = f'{lineno} {self.text}'

        line_text_osct = (

            self.get_onscreen_text(
                text_for_osct,
                mayChange=False,
                parent=self.np,
            )

        )

        line_text_osct_pm = NodePath2DPosManager(line_text_osct)

        ##

        message_bg_np = self.np.attachNewNode("message bg")
        message_bg_pm = self.message_bg_pm = (
            NodePath2DPosManager(message_bg_np)
        )

        message_fg_np = self.np.attachNewNode("message fg")
        message_fg_pm = NodePath2DPosManager(message_fg_np)

        warning_icon_osct = (

            OnscreenText(
                parent=message_fg_np,
                text=NAME_TO_ICON_CHAR_MAP['warning-sign'],
                font=ICON_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(1., 0., 0., 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        warning_icon_osct_pm = NodePath2DPosManager(warning_icon_osct)

        error_msg_osct = (

            self.get_onscreen_text(
                click_me_message,
                mayChange=False,
                parent=message_fg_np,
            )

        )

        error_msg_osct_pm = NodePath2DPosManager(error_msg_osct)

        error_msg_osct_pm.midleft = (
            warning_icon_osct_pm.right + 10,
            warning_icon_osct_pm.centery,
        )

        ##

        width, height = (
            round(dimension) + 20
            for dimension in message_fg_pm.size
        )

        color = (1., 1., .2)

        bg_body_np = PANEL_BG_NP_GETTER_MAP[(width, height, color)]()
        message_bg_np.attachNewNode(bg_body_np.node())

        message_bg_pm.topleft = (
            line_text_osct_pm.left + 50,
            line_text_osct_pm.bottom - 10,
        )

        message_fg_pm.center = message_bg_pm.center


    def get_char_width(self):

        cwm = self._char_width_map
        key = (MONO_SANS_FONT, self.scale)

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
                font=MONO_SANS_FONT,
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

        if not hasattr(self, 'text_slices'):
            return

        cw = self.char_width
        tw = self.tab_width

        offset_sum = 0

        for text_slice, child in (

            # skip first slice, since we know it doesn't start with
            # whitespace, because it starts with the line number

            islice(
                zip(self.text_slices, self.slices_np.children),
                1,
                None
            )

        ):

            offset_sum += sum(
                cw if c == ' ' else tw
                for c in takewhile(is_space_or_tab, text_slice)
            )

            if offset_sum:
                move_leaf_nodes(child, offset_sum, 0)

    def position_widget(self):

        if hasattr(self, 'widget'):

            self.widget.pm.topleft = (
                self.value_osct_pm.left,
                self.value_osct_pm.bottom - FONT_SCALE,
            )

    def on_mouse_click(self, mouse_pos):

        if (
            hasattr(self, 'widget')
            and self.widget.pm.collidepoint(*mouse_pos)
        ):

            self.widget.on_mouse_click(mouse_pos)

        elif (
            hasattr(self, 'error_message')
            and self.message_bg_pm.collidepoint(*mouse_pos)
        ):

            self.pressed = True

            base.taskMgr.add(
                self.watch_mouse,
                "Watch Mouse (single line with error)",
            )

    def on_mouse_release(self, mouse_pos):

        if (
            hasattr(self, 'widget')
            and self.widget.pm.collidepoint(*mouse_pos)
        ):

            self.widget.on_mouse_release(mouse_pos)

        elif (
            hasattr(self, 'error_message')
            and self.message_bg_pm.collidepoint(*mouse_pos)
        ):

            ### if flag is on, turn it off

            if self.pressed:
                self.pressed = False

            ### if it is off, leave the method (we must only execute
            ### this method if line was previously "pressed")
            else:
                return

            self.trigger_error_message_dialog()

    def watch_mouse(self, task):

        ### if the pressed flag is off, it means the task is done

        if not self.pressed:
            return task.done

        ### if mouse is out of screen, task is done
        ###
        ### we just turn off the pressed flag before being done with the task

        if (mouse_pos := get_mouse_pos()) is None:

            self.pressed = False
            return task.done

        ### if the mouse does not collide with the pressed visual anymore,
        ### the task is done
        ###
        ### we just turn off the pressed flag before being done with the task

        if not self.message_bg_pm.collidepoint(*mouse_pos):

            self.pressed = False
            return task.done

        ### otherwise, the task goes on
        return task.cont

    def get_slice_text(self):
        return self.value_osct.getText()

    def set_slice_text(self, new_text):

        self.value_osct.setText(new_text)

        align_relative_to_each_other(
            self.slice_pms,
            retrieve_pos_from='topright',
            assign_pos_to='topleft',
            offset_pos_by=(4, 0),
        )

        self.check_indentation()

        ### update stored slice and text

        text_slices = self.text_slices
        standin_slice_index = self.standin_slice_index

        text_slices[standin_slice_index] = new_text

        self.text = (

            # second slice minus the first character, since it
            # is a space character used to separate the line number
            # (on the first slice) and the text on this second slice
            text_slices[1][1:]

            # plus the remaining slices concatenated
            + ''.join(text_slices[2:])

        )

        ### update shader
        REFS.states.shader_controls.update_shader_visualization()

        ### indicate unsaved changes (by adding asterisk to window title)
        indicate_unsaved_changes()

    def get_shader_text(self):
        return (SYNTAX_COLORS_MANAGER.remove_highlighting(self.text),)

    def trigger_error_message_dialog(self):

        next_state = REFS.state

        def func(_):

            ### set current state as the next one when leaving dialog
            REFS.next_state = next_state

        ###

        REFS.states.dialog_manager.request(

            value_receiver_func = func,

            message=self.error_message,
            dismissable=True,

        )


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
        self.pressed = False
        self.swshi = swshi

        ### nodepath representing this object
        self.np = parent.attachNewNode('multiline_comment')

        ### helper object to position this node hierarchy when needed
        self.pm = NodePath2DPosManager(self.np)

        ###

        range_obj, lines = lines_info

        self.lines = [

            SingleLine(
                swshi,
                self.np,
                line_info=(index, line),
                scale=scale,
            )

            for index, line in zip(range_obj, lines)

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

        align_relative_to_each_other(
            self.lines_pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -10),
        )

    def collapse(self):

        align_relative_to_each_other(
            self.lines_pms,
            retrieve_pos_from='topleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -1),
        )

    def check_indentation(self):

        for line in self.lines:
            line.check_indentation()

    def position_widget(self):
        pass

    def on_mouse_click(self, mouse_pos):

        self.pressed = True
        base.taskMgr.add(self.watch_mouse, "Watch Mouse (multiline comment)")

    def watch_mouse(self, task):

        ### if the pressed flag is off, it means the task is done

        if not self.pressed:
            return task.done

        ### if mouse is out of screen, task is done
        ###
        ### we just turn off the pressed flag before being done with the task

        if (mouse_pos := get_mouse_pos()) is None:

            self.pressed = False
            return task.done

        ### if the mouse does not collide with the pressed visual anymore,
        ### the task is done
        ###
        ### we just turn off the pressed flag before being done with the task

        if not self.pm.collidepoint(*mouse_pos):

            self.pressed = False
            return task.done

        ### otherwise, the task goes on
        return task.cont

    def on_mouse_release(self, mouse_pos):

        ### if flag is on, turn it off

        if self.pressed:
            self.pressed = False

        ### if it is off, leave the method
        ### (we must only execute this method if
        ### this multiline comment was previously
        ### "pressed")
        else:
            return


        ### XXX rename "node/nodes" variables to "nodepath/nodepaths"
        ### or "np/nps", since it is important to make clear distinction
        ### between what is a node and what is a nodepath (a handle to
        ### a node

        nodes = [*yield_leaf_nodes(self.swshi.np)]

        start_pos_map = {

            node: node.get_pos()
            for node in nodes

        }

        if self.collapsed:
            self.expand()

        else:
            self.collapse()

        self.swshi.realign()

        end_pos_map = {

            node: node.get_pos()
            for node in nodes

        }

        self.collapsed = not self.collapsed

        parallel = (

            Parallel(

                *(

                    LerpPosInterval(
                        node,
                        .4, # seconds
                        end_pos_map[node],
                        startPos=start_pos_map[node],
                        blendType='easeInOut',
                    )

                    for node in nodes

                )

            )

        )

        interval_state = REFS.states.interval

        interval_state.prepare(interval=parallel, fallback_state=REFS.state)
        REFS.next_state = interval_state

    def get_shader_text(self):

        return chain.from_iterable(
            line.get_shader_text()
            for line in self.lines
        )

