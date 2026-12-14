"""Facility with state for dragging mouse to increment/decrement entry."""

### standard library import
from functools import partial


### local imports

from ...config import REFS

from ...p3dsetup import (
    base,
    is_key_pressed,
    hide_cursor,
    show_cursor,
    get_mouse_pos,
)



def _get_screen_center():

    return tuple(
        dimension // 2
        for dimension in base.win.getSize()
    )

## number with which to divide the amount of mouse movement
## before converting it into incremented/decremented value;
## this must be >= 1;
MOUSE_ATTENUATION = 50


class IntFloatEntryDraggingState:
    """State that increments/decrements int float entry as mouse is dragged."""

    def __init__(self):
        """Define and store event handler map."""

        self.event_handler_map = {
            'mouse1-up': self.on_mouse_release,
            'shift': partial(self.change_shift_influence, True),
            'shift-up': partial(self.change_shift_influence, False),
        }

    def prepare(self, int_float_entry, fallback_state):

        self.int_float_entry = int_float_entry
        self.base_value = int_float_entry.value

        self.clamp_max = int_float_entry.clamp_max
        self.clamp_min = int_float_entry.clamp_min

        self.fallback_state = fallback_state

        self.wait_for_cursor = True

        self.initial_mouse_pos = (

            tuple(
                round(coordinate) * signal
                for coordinate, signal in zip(mouse_pos, (1, -1))
            )

            if (mouse_pos := get_mouse_pos()) is not None

            else _get_screen_center()

        )

    def enter(self):

        hide_cursor()

        self.int_float_entry.drag_mode_osct.show()

        self.pointer_moving_supported = (
            base.win.movePointer(0, *_get_screen_center())
        )

        ### define the influence of the state of the
        ### shift key in how the value displayed is
        ### incremented/decremented;
        ###
        ### this also has the desired side-effects of:
        ###
        ### 1) setting the origin of the mouse dragging
        ###    movement to the center of the screen
        ### 2) setting the current value displayed in the
        ###    widget as the base value which will be
        ###    incremented/decremented whenever the mouse
        ###    moves
        self.change_shift_influence(is_key_pressed('shift'))

        ###
        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def change_shift_influence(self, shift_pressed):
        """Perform setups according to state of shift key.

        Parameters
        ==========
        shift_pressed (boolean)
            indicates whether the shift key is pressed,
            and thus whether to enable or not the influence
            of the shift button in how the mouse dragging
            affects the incrementation of the value displayed
            in the widget.
        """
        ### define the value of the increment used
        ### to increment/decrement the value displayed
        ### in the widget

        self.increment = (

            self.int_float_entry.preciser_drag_increment
            if shift_pressed

            else self.int_float_entry.normal_drag_increment

        )

        self.int_float_entry.drag_mode_osct.setText(
            "Holding shift for greater precision"
            if shift_pressed
            else "Hold shift for greater precision"
        )

        ### assign the current value displayed as the
        ### base value which will be the target of the
        ### incrementation/decrementation performed
        ### whenever the mouse moves
        self.base_value = self.int_float_entry.value

        ### set the origin of the mouse dragging movement
        ### to the center of the screen
        self.dragging_origin_x = _get_screen_center()[0]


    def exit(self):

        if self.pointer_moving_supported:
            base.win.movePointer(0, *self.initial_mouse_pos)

        show_cursor()
        self.int_float_entry.drag_mode_osct.hide()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def update(self):

        ### exit earlier in any of the scenarios below

        if (
            not self.pointer_moving_supported
            or (mouse_pos := get_mouse_pos()) is None
        ):

            REFS.next_state = self.fallback_state
            return

        ### temporary check in order to wait for cursor to be moved
        ### to center of screen the first few times this routine is
        ### executed

        if self.wait_for_cursor:

            x_diff = abs(mouse_pos[0] - self.dragging_origin_x)

            if x_diff > 10:
                return

            else:
                self.wait_for_cursor = False

        ### otherwise we increment/decrement value based on delta x of
        ### mouse movement
        mouse_x = mouse_pos[0]

        ### calculate the distance between the position of
        ### the mouse in x and the position x from where
        ### the dragging movement began
        ###
        ### the amount incremented/decremented from the
        ### value of the widget is proportional to such
        ### distance;
        delta_x_in_pixels = mouse_x - self.dragging_origin_x

        ### however, before we use it, we attenuate it
        ### a bit, to compensate for the massive number
        ### of pixels the mouse can suddenly traverse
        attenuated_delta_x = delta_x_in_pixels // MOUSE_ATTENUATION

        ### we finally calculate the increment in the value
        ### of the widget using the distance we just
        ### calculated multiplied by the current increment
        value_increment = attenuated_delta_x * self.increment

        ### the value of the widget is obtained by summing
        ### the base value with the increment
        value = self.base_value + value_increment

        ### however, before using such value, we must
        ### clamp it
        clamped_value = self.clamp_max(self.clamp_min(value))

        ### we then set the value in the entry

        self.int_float_entry.update_value(
            self.int_float_entry.ensure_num_type(clamped_value)
        )

        ### get screen center and its x component

        screen_center = _get_screen_center()
        screen_centerx = screen_center[0]

        ### we must execute extra setups depending on
        ### whether the value was actually clamped or not


        ## if the value wasn't clamped, we increment the
        ## position of the mouse dragging origin with the
        ## horizontal distance between the center of the
        ## screen and the mouse position at the beginning
        ## of this method

        if clamped_value == value:
            self.dragging_origin_x += screen_centerx - mouse_x

        ## otherwise, set the clamped value as the new
        ## base value and reset the mouse dragging origin
        ## to the center of the screen

        else:

            self.base_value = clamped_value
            self.dragging_origin_x = screen_centerx

        ### finally center the mouse in the screen
        base.win.movePointer(0, *screen_center)

    def on_mouse_release(self):
        REFS.next_state = self.fallback_state


dragging_state = IntFloatEntryDraggingState()
