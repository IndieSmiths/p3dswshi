"""Facility with state for dragging mouse to increment/decrement entry."""

### local imports

from ...config import REFS

from ...p3dsetup import (
    base,
    enable_relative_mouse_mode,
    disable_relative_mouse_mode,
    get_mouse_pos,
)



class IntFloatEntryDraggingState:
    """State that increments/decrements int float entry as mouse is dragged."""

    def __init__(self):
        """Define and store event handler map."""

        self.event_handler_map = {
            'mouse1-up': self.on_mouse_release,
        }

    def prepare(self, int_float_entry, fallback_state):

        self.int_float_entry = int_float_entry
        self.fallback_state = fallback_state

    def enter(self):

        print()
        enable_relative_mouse_mode()

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def exit(self):

        disable_relative_mouse_mode()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def update(self):

        ### there is no need to check whether mouse is out of screen (we assume
        ### it is in relative mouse mode)

        ### increment/decrement value based on delta x of mouse movement

        delta_x = (

            # mouse x
            get_mouse_pos()[0]

            # screen centerx
            - (base.win.getXSize() // 2)

        )

        if delta_x:
            print(f"{delta_x=}", end='\r')


    def on_mouse_release(self):

        REFS.next_state = self.fallback_state
        print()


dragging_state = IntFloatEntryDraggingState()
