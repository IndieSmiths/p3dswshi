"""Facility with state where users navigate the visualization."""

### standard library import
from functools import partial


### local imports

from ..p3dsetup.constants import base, get_mouse_pos

from .sharedresources import taskbar



class VisualizationNavigation:
    """State where users navigate the visualization to inspect it."""

    def __init__(self):

        self.next_state_name = ''

        self.event_handler_map = {

            'tab': ( 

                partial(
                    setattr,
                    self,
                    'next_state_name',
                    'controls_navigation',
                )

            ),

            'mouse1-up': self.on_mouse_release,

        }

    def enter(self):

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def on_mouse_release(self):

        ## if we manage to obtain the mouse position...

        if (mouse_pos := get_mouse_pos()) is not None:

            ## set the visualization navigation as the next state
            ## if the mouse pos collides with the respective button

            if (
                taskbar.get_name_of_colliding(*mouse_pos)
                == 'shader_controls'
            ):

                self.next_state_name = 'controls_navigation'
                break

    def update(self):

        if self.next_state_name:

            next_state_name = self.next_state_name
            self.next_state_name = ''

            return next_state_name
