"""Facility with state where users navigate the visualization."""

### standard library import
from functools import partial


### local imports

from .config import REFS

from .p3dsetup import base, get_mouse_pos

from .sharedresources import toolbar, contextbar



class VisualizationNavigationState:
    """State where users navigate the visualization to inspect it."""

    def __init__(self):

        self.event_handler_map = {

            'tab': self.set_shader_controls_as_next_state,
            'mouse1-up': self.on_mouse_release,
            'mouse1': self.on_mouse_click,
            'escape': base.userExit,

        }

    def set_shader_controls_as_next_state(self):

        sc = REFS.states.shader_controls
        REFS.next_state = sc

        contextbar.highlight_button(
            'frag_shader_controls'
            if REFS.shader_controls_key == 'frag'
            else 'vert_shader_controls'
        )

    def enter(self):

        REFS.states.shader_controls.hide_swshis()

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def on_mouse_click(self):

        ### return earler if we do not manage to obtain the mouse position

        if (mouse_pos := get_mouse_pos()) is None:
            return

        ### if mouse collides with a button from toolbar

        if toolbar.button_collided(*mouse_pos, action='press'):
            pass

        else:
            contextbar.get_name_of_colliding(*mouse_pos, action='press')

    def on_mouse_release(self):

        ### return earler if we do not manage to obtain the mouse position
        if (mouse_pos := get_mouse_pos()) is None: return

        ### if mouse collides with a button from toolbar...

        if toolbar.button_collided(*mouse_pos, action='release'):
            pass

        ### if mouse collides with a button from contextbar...

        elif (
            button_name
            := contextbar.get_name_of_colliding(*mouse_pos, action='release')
        ):

            ## set the shader controls as the next state if the mouse pos
            ## collides with one of the corresponding buttons

            if button_name == 'frag_shader_controls':

                REFS.shader_controls_key = 'frag'
                REFS.next_state = REFS.states.shader_controls

            elif button_name == 'vert_shader_controls':

                REFS.shader_controls_key = 'vert'
                REFS.next_state = REFS.states.shader_controls


    def update(self):
        pass
