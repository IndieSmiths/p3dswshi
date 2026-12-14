"""Facility for entry widget to hold/edit integer or floating-point numbers."""

### standard library import

from functools import partial

from ast import literal_eval


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import (
    CardMaker,
    TextNode,
    PNMImage,
    PNMPainter,
    PNMBrush,
    LVecBase4f,
)


### local imports

from ...config import REFS

from ...p3dsetup import (
    base,
    get_mouse_pos,
    MONO_SANS_FONT,
    ICON_FONT,
    NAME_TO_ICON_CHAR_MAP,
    SYNTAX_COLORS_MANAGER,
    FONT_SCALE,
)

from ...pixel2dnputils.posmgmt import NodePath2DPosManager
from ...pixel2dnputils.visualsmgmt import NodePath2DVisualsManager

from .draggingstate import dragging_state

from .numeval import numeric_evaluation

from .constants import ALLOWED_CHARS



TYPE_NAMES_TO_TYPE = {
    'integer': int,
    'floating': float,
}


NUM_TYPE_ENSURING_OPERATIONS = {
    int: round,
    float: float,
}


## identity function
return_untouched = lambda num: num

## empty function
empty_function = lambda: None


## custom formatter
RANGE_ERROR_FORMATTER = "{} argument must be of the following type: {}".format

## text filter (for when typing text on the widget)
text_filter = (
    lambda text: ''.join(char for char in text if char in ALLOWED_CHARS)
)


class IntFloatEntry:

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        type_name='integer', # 'integer' or 'floating'
        width=400,
        ndigits=None,
        min_value=None,
        max_value=None,
        normal_drag_increment=None,
        preciser_drag_increment=None,
        normal_click_increment=None,
        preciser_click_increment=None,

        name="int float entry",

    ):

        ###

        self.glsl_line = glsl_line
        self.pressing_mouse_while_hovering = False
        self.last_mouse_x = None
        self.ndigits = ndigits

        ###

        if type_name not in TYPE_NAMES_TO_TYPE:

            allowed_type_names = tuple(TYPE_NAMES_TO_TYPE)

            raise ValueError(
                f"'type_name' must be either of {allowed_type_names!r}"
            )

        self.type = TYPE_NAMES_TO_TYPE[type_name]

        self.ensure_num_type = NUM_TYPE_ENSURING_OPERATIONS[self.type]

        ###

        if not isinstance(width, int) or width < 400:
            raise RuntimeError("width must be integer >= 400")

        self.width = width

        ###

        self.value = (

            literal_eval(

                SYNTAX_COLORS_MANAGER
                .remove_highlighting(self.glsl_line.get_slice_text())

            )

        )

        ###

        ### process the normal and precision drag increment arguments
        ### (they contain the amount to be added to the widget value
        ### depending on direction and amount of pixels travelled by
        ### the mouse cursor horizontally when the value
        ### incrementation/decrementation by mouse dragging is active

        ## provide default values for arguments if not provided

        if normal_drag_increment is None:
            normal_drag_increment = self.ensure_num_type(10)

        if preciser_drag_increment is None:
            preciser_drag_increment = self.ensure_num_type(1)

        ## check the arguments typing

        msg = (
            "{} must be of type hinted by the"
            " 'type_name' argument, which is"
            " one of the following: {}"
        )

        if type(normal_drag_increment) is not self.type:
            raise TypeError(msg.format("normal_drag_increment", self.type))

        if type(preciser_drag_increment) is not self.type:
            raise TypeError(msg.format("preciser_drag_increment", self.type))

        ## to guarantee the proper functioning of the feature, the arguments
        ## must always be positive

        msg = "{} must be positive."

        if normal_drag_increment < 0:
            raise ValueError(msg.format("normal_drag_increment"))

        if preciser_drag_increment < 0:
            raise ValueError(msg.format("preciser_drag_increment"))

        ## as an usability measure to guarantee the feature always works
        ## as intended, we decided to enforce ## the following rule:
        ## the normal drag increment must always be greater than or equal
        ## to the preciser increment

        if normal_drag_increment < preciser_drag_increment:

            raise ValueError(
                "normal_drag_increment must be >= preciser_drag_increment."
            )

        ## finally store them

        self.normal_drag_increment = normal_drag_increment
        self.preciser_drag_increment = preciser_drag_increment


        ### process the normal and precision click increment arguments
        ### (they contain the amount to be added to the widget value
        ### depending on the arrow button clicked)

        ## provide default values for arguments if not provided

        if normal_click_increment is None:
            normal_click_increment = self.ensure_num_type(10)

        if preciser_click_increment is None:
            preciser_click_increment = self.ensure_num_type(1)

        ## check the arguments typing

        msg = (
            "{} must be of type hinted by the 'type_name' argument,"
            " which is: {}"
        )

        if type(normal_click_increment) is not self.type:

            raise TypeError(
                msg.format("normal_click_increment", self.type)
            )

        if type(preciser_click_increment) is not self.type:

            raise TypeError(
                msg.format("preciser_click_increment", self.type)
            )

        ## to guarantee the proper functioning of the feature, the arguments
        ## must always be positive

        msg = "{} must be positive."

        if normal_click_increment < 0:
            raise ValueError(msg.format("normal_click_increment"))

        if preciser_click_increment < 0:
            raise ValueError(msg.format("preciser_click_increment"))

        ## as an usability measure to guarantee the feature always works
        ## as intended, we decided to enforce the following rule:
        ## the normal_click_increment must always be greater than or equal
        ## to the preciser increment

        if normal_click_increment < preciser_click_increment:

            raise ValueError(
                "normal_click_increment must be >= preciser_click_increment."
            )

        ## finally store them

        self.normal_click_increment = normal_click_increment
        self.preciser_click_increment = preciser_click_increment

        ### process range constraining arguments
        self.set_range(min_value, max_value)

        ###
        self.name = name

        ###
        self.build_visuals()

    def set_range(self, min_value, max_value):

        value = self.value

        ### process range constraining arguments

        range_is_constrained = (

            min_value is not None
            and max_value is not None

        )

        ## make extra checks/assignments depending on
        ## whether or not the range is constrained

        if range_is_constrained:

            ## ensure the maximum value is greater than or
            ## at least equal to the minimum value

            if not (max_value >= min_value):

                raise ValueError(
                    "arguments must follow rule: max_value >= min_value."
                )

            ## store values that will be needed for the
            ## update_range_visuals method

            # difference between maximum and minimum values
            self.difference = max_value - min_value

            # mininum value
            self.min_value = min_value

        ## define extra operation to update the widget's
        ## surface, depending on whether the widget's
        ## range is constrained or not

        self.range_visuals_routine = (

            self.update_range_visuals
            if range_is_constrained

            else empty_function

        )

        ## define minimum and maximum value clamping
        ## operations, according to whether the
        ## corresponding arguments are None or not;
        ##
        ## we also check whether the 'min_value' and
        ## 'max_value' arguments, when numeric, are of an
        ## allowed type;
        ##
        ## we also check whether the value is within the
        ## interval defined by the 'min_value'/'max_value'
        ## arguments, if applicable (that is, if the value
        ## is numeric, check whether it complies with
        ## the 'min_value'/'max_value' arguments which
        ## are numeric too;

        # if min_value is not None, that is, if it is numeric, check wheter
        # it is of an allowed type and perform additional setups

        if min_value is not None:

            ## if given minimum value is not one of the expected type
            ## a ValueError must be raised to indicate this forbidden
            ## scenario

            if type(min_value) is not self.type:

                raise ValueError(
                    RANGE_ERROR_FORMATTER("min_value", self.type)
                )

            ## otherwise, we store a partial of the max
            ## function with the minimum value as the
            ## clamping operation;
            ##
            ## note: remember that to clamp to a
            ## minimum value, we should use max since
            ## we want min_value to have preference
            ## over values below it; it's how a
            ## minimum value is supposed to work;
            ##
            ## we also check whether the value, if numeric,
            ## complies with the defined boundary

            else:

                ## store clamping operation
                self.clamp_min = partial(max, min_value)

                ## if the value is #below the minimum value allowed,
                ## raise an error explaining the problem

                if value < min_value:

                    msg = (
                        "value must be "
                        + ">= "
                        + str(min_value)
                    )

                    raise ValueError(msg)

        # if min_value is None, though, it means no minimum
        # value clamping must take place, so we set a
        # dummy clamping operation, one which returns the
        # value as-is, without changing it
        else:
            self.clamp_min = return_untouched

        # if max_value is not None, that is, if it is
        # numeric, check wheter it is of an allowed type
        # and perform additional setups

        if max_value is not None:

            ## if given maximum value is not one of the expected type
            ## a ValueError must be raised to indicate this forbidden
            ## scenario

            if type(max_value) is not self.type:

                raise ValueError(
                    RANGE_ERROR_FORMATTER("max_value", self.type)
                )

            ## otherwise, we store a partial of the min
            ## function with the maximum value as the
            ## clamping operation;
            ##
            ## note: remember that to clamp to a
            ## maximum value, we should use min since
            ## we want max_value to have preference
            ## over values above it; it's how a
            ## maximum value is supposed to work;
            ##
            ## we also check whether the value, if numeric,
            ## complies with the defined boundary

            else:

                ## store clamping operation
                self.clamp_max = partial(min, max_value)

                ## if the value is above the maximum value allowed,
                ## raise an error explaining the problem

                if value > max_value:

                    msg = (
                        "value must be "
                        + "<= "
                        + str(max_value)
                    )

                    raise ValueError(msg)

        # if max_value is None, though, it means no maximum
        # value clamping must take place, so we set a
        # dummy clamping operation, one which returns the
        # value as-is, without changing it
        else:
            self.clamp_max = return_untouched

    def _setup_range_visuals(self):

        bg_image = PNMImage(self.width, round(FONT_SCALE * 1.2))
        bg_image.fill(.8, .8, .8)

        ###

        painter = self.pnm_painter = PNMPainter(bg_image)

        solid_brush = (

            PNMBrush.make_pixel(
                LVecBase4f(.4, .8, .4, 1.),
                PNMBrush.BE_set,
            )

        )

        painter.setPen(solid_brush)
        painter.setFill(solid_brush)

        ###

        self.bg_visuals_manager = (
            NodePath2DVisualsManager(bg_image, keep_images=True)
        )

    def update_range_visuals(self):
        """Draw colored background with width proportional to value.

        That is, proportional to how much of the possible range the value
        represents, i. e., the percentage.
        """

        try:
            factor = (self.value - self.min_value) / self.difference

        except ZeroDivisionError:
            factor = 1

        ###

        vm = self.bg_visuals_manager

        vm.pnm_image.fill(.8, .8, .8)

        size = vm.pnm_image.size

        range_width = round((size[0]-1) * factor)

        if range_width:

            topleft = (0, 0)
            bottomright = (range_width, size[1]-1)

            self.pnm_painter.drawRectangle(*topleft, *bottomright)

        vm.update_texture_visuals()

    def build_visuals(self):

        np = self.np = (
            self
            .glsl_line
            .widgets_np
            .attachNewNode("int float entry")
        )

        self.pms = pms = []

        title_text = self.name if self.name else "int float entry"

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

        pms.append(title_pm)

        ### bg body

        ## if range is constrained...

        if self.range_visuals_routine == self.update_range_visuals:

            self._setup_range_visuals()
            bg_np = self.bg_visuals_manager.attach_new_node_to_parent(np)
            self.update_range_visuals()


        ## otherwise

        else:

            _bg_cm = CardMaker("int float entry bg")
            _bg_cm.setFrame(0, self.width, -round(FONT_SCALE * 1.2), 0)

            bg_np = np.attachNewNode(_bg_cm.generate())
            bg_np.setColor(.8, .8, .8, 1.)

        bg_pm = self.bg_pm = NodePath2DPosManager(bg_np)

        pms.append(bg_pm)

        ###
        bg_pm.topleft = (title_pm.left, title_pm.bottom - 10)

        ###

        ###

        arrow_oscts = self.arrow_oscts = []
        arrow_pms = self.arrow_pms = []

        for char_name in (
            'backward',
            'caret-left',
            'caret-right',
            'forward',
        ):

            osct = (

                OnscreenText(
                    parent=np,
                    text=NAME_TO_ICON_CHAR_MAP[char_name],
                    font=ICON_FONT,
                    scale=FONT_SCALE,
                    pos=(0, -0), # bottomleft
                    fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                    align=TextNode.ALeft,
                    mayChange=False,
                )

            )

            arrow_oscts.append(osct)
            arrow_pms.append(NodePath2DPosManager(osct))

        pms.extend(arrow_pms)

        highleft_pm, lowleft_pm, lowright_pm, highright_pm = arrow_pms

        highleft_pm.midleft = bg_pm.midleft

        lowleft_pm.midleft = (
            highleft_pm.right + 5,
            highleft_pm.centery,
        )

        highright_pm.midright = bg_pm.midright
        lowright_pm.midright = (
            highright_pm.left - 5,
            highright_pm.centery,
        )

        self.highleft_pm = highleft_pm
        self.lowleft_pm = lowleft_pm
        self.lowright_pm = lowright_pm
        self.highright_pm = highright_pm


        ###

        self.increment_values = (
            -self.normal_click_increment,
            -self.preciser_click_increment,
            self.preciser_click_increment,
            self.normal_click_increment,
        )

        ###
        ###

        value_osct = self.value_osct = (

            OnscreenText(
                parent=np,
                text=str(self.value),
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(0., 0., 0., 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        value_osct_pm = NodePath2DPosManager(value_osct)

        pms.append(value_osct_pm)

        value_osct_pm.midleft = (
            lowleft_pm.right + FONT_SCALE,
            lowleft_pm.centery,
        )

        ###

        drag_mode_osct = self.drag_mode_osct = (

            OnscreenText(
                parent=np,
                text='dragging',
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        drag_mode_osct.hide()

        drag_mode_osct_pm = NodePath2DPosManager(drag_mode_osct)

        drag_mode_osct_pm.topleft = (
            bg_pm.left,
            bg_pm.bottom - 10,
        )

        pms.append(drag_mode_osct_pm)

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
            title_pm.bottom + 5,
        )

        pms.append(arrow_pm)

    def on_mouse_click(self, mouse_pos):

        self.pressing_mouse_while_hovering = True
        self.last_mouse_x = mouse_pos[0]

        base.taskMgr.add(
            self.watch_next_mouse_movement,
            "Watch next mouse movement on entry (int float entry)"
        )

    def watch_next_mouse_movement(self, task):

        ### if mouse not pressed anymore, task is done

        if not self.pressing_mouse_while_hovering:
            return task.done

        ### if mouse is out of screen, task is done
        ###
        ### revert attributes before removing task

        if (mouse_pos := get_mouse_pos()) is None:

            self.pressing_mouse_while_hovering = False
            self.last_mouse_x = None

            return task.done

        ### if mouse pos is different from last recorded one, we request a
        ### state switch to one that tracks the mouse horizontal movement
        ### in order to increment/decrement the entry's value as long as the
        ### mouse button is held;
        ###
        ### also revert attributes and remove task

        if mouse_pos[0] != self.last_mouse_x:

            dragging_state.prepare(self, REFS.states.shader_controls)
            REFS.next_state = dragging_state

            self.pressing_mouse_while_hovering = False
            self.last_mouse_x = None

            return task.done

        ### otherwise, the task goes on
        return task.cont

    def on_mouse_release(self, mouse_pos):

        if not self.pressing_mouse_while_hovering:
            return

        ###

        self.pressing_mouse_while_hovering = False
        self.last_mouse_x = None

        x, y = mouse_pos

        if self.lowleft_pm.right < x < self.lowright_pm.left:

            REFS.states.typing.prepare(

                text=str(self.value),
                body_pm=self.bg_pm,
                fallback_state=REFS.states.shader_controls,
                text_receiver_func=self.process_typed_text,
                text_filter=text_filter,
                on_entry=self.hide_body_contents,
                on_exit=self.show_body_contents,

            )

            REFS.next_state = REFS.states.typing

        else:

            for increment, pm in zip(self.increment_values, self.arrow_pms):

                if pm.collidepoint(*mouse_pos):

                    self.update_value(self.value + increment)
                    return

    def process_typed_text(self, text):

        try:
            value = numeric_evaluation(text)

        except Exception as err:
            print(err)

        else:

            if isinstance(value, (int, float)):
                self.update_value(self.ensure_num_type(value))

    def update_value(self, new_value):

        new_value = self.clamp_min(self.clamp_max(new_value))

        if self.type is float and self.ndigits is not None:

            text = format(new_value, f'.{self.ndigits}f')
            new_value = round(new_value, self.ndigits)

        else:
            text = str(new_value)

        if new_value != self.value:

            self.value = new_value
            self.range_visuals_routine()
            self.value_osct.setText(text)
            self.glsl_line.set_slice_text(SYNTAX_COLORS_MANAGER.wrap_float(text))

    def hide_body_contents(self):

        for arrow in self.arrow_oscts:
            arrow.hide()

        self.value_osct.hide()

    def show_body_contents(self):

        for arrow in self.arrow_oscts:
            arrow.show()

        self.value_osct.show()

