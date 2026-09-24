"""Facility with state where users navigate controls (text and widgets)."""

### standard library import
from functools import partial


### local imports

from ...p3dsetup.constants import (
    base,
    gui_anchor_np,
    is_key_pressed,
    get_mouse_pos,
    Layers2D,
)

from ...our3rdlibs.pixel2dutils import move_leaf_nodes

from ..sharedresources import taskbar

from .shaderinterface import StandinWidgetsShaderInterface





text="""
Hello, my friend! We meet again!
It's been a while! Where should we begin?
Feels like forever!

Within my heart are memories
of perfect love that you gave to me.
Oh, I remember!
""".strip()



class ControlsNavigation:
    """State where users navigate text and widgets to interact with them."""

    def __init__(self):

        self.next_state_name = ''

        self.text2d = (

            StandinWidgetsShaderInterface(
                parent=gui_anchor_np,
                shader_text=text,
            )

        )

        self.go_to_origin()
        self.text2d.np.ls()

        ###

        text_np = self.text2d.np

        text_np.set_bin('fixed', int(Layers2D.ONE))

        transform_scale = 20

        self.key_name_to_movement_op = {

            key_name: (

                partial(

                    ## operation to move leaf node components
                    move_leaf_nodes,

                    ## nodepath
                    text_np,

                    ## deltas (amount to increment/decrement)

                    delta_x * transform_scale,
                    delta_z * transform_scale,

                )

            )

            for key_name, (delta_x, delta_z) in zip(

                'wasd',

                (
                    (0, -1),
                    (1, 0),
                    (0, 1),
                    (-1, 0),
                ),

            )

        }

        ### 

        self.event_handler_map = {

            'home': self.go_to_origin,

            'tab': ( 

                partial(
                    setattr,
                    self,
                    'next_state_name',
                    'visualization_navigation',
                )

            ),

            'mouse1-up': self.on_mouse_release,

        }

    def enter(self):

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

        self.text2d.np.show()

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        self.text2d.np.hide()

    def go_to_origin(self):

        self.text2d.pm.left = taskbar.pm.left
        self.text2d.pm.top = taskbar.pm.bottom - 20

    def on_mouse_release(self):

        ## if we manage to obtain the mouse position...

        if (mouse_pos := get_mouse_pos()) is not None:

            ## set the visualization navigation as the next state
            ## if the mouse pos collides with the respective button

            if (
                taskbar.get_name_of_colliding(*mouse_pos)
                == 'visualization_controls'
            ):

                self.next_state_name = 'visualization_navigation'


    def update(self):

        if self.next_state_name:

            next_state_name = self.next_state_name
            self.next_state_name = ''

            return next_state_name

        ### move text if the wasd keys are pressed

        w, a, s, d = (is_key_pressed(key_name) for key_name in 'wasd')

        key2movement_op = self.key_name_to_movement_op

        if w and not s:
            key2movement_op['w']()

        elif s and not w:
            key2movement_op['s']()

        if a and not d:
            key2movement_op['a']()

        elif d and not a:
            key2movement_op['d']()
