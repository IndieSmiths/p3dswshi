"""Facility with state where users navigate the visualization."""

### standard library import
from functools import partial


### local imports
from ..p3dsetup.constants import base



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

        }

    def enter(self):

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def update(self):

        if self.next_state_name:

            next_state_name = self.next_state_name
            self.next_state_name = ''

            return next_state_name
