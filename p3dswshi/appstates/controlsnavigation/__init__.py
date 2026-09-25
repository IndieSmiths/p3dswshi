"""Facility with state where users navigate controls (text and widgets)."""

### standard library imports

from pathlib import Path

from functools import partial


### local imports

from ...config import REFS, SHADERS_DIR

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



class ControlsNavigation:
    """State where users navigate text and widgets to interact with them."""

    def __init__(self):

        self.next_state_name = ''

        swshi_map = self.swshi_map = {

            key_name: (

                StandinWidgetsShaderInterface(

                    parent=gui_anchor_np,
                    shader_text=(

                        (
                            SHADERS_DIR / f'{key_name}.{key_name}'
                        ).read_text(encoding='utf-8')

                    ),

                )

            )

            for key_name in ('vert', 'frag')

        }

        self.swshi = swshi_map[REFS.shader_controls_key]

        self.go_to_origin()

        ###

        for swshi in swshi_map.values():

            swshi.pm.left = taskbar.pm.left
            swshi.pm.top = taskbar.pm.bottom - 20

            swshi.np.set_bin('fixed', int(Layers2D.ONE))
            swshi.np.hide()

        ###

        transform_scale = 20

        self.key_name_to_deltas = {

            key_name: (

                ## deltas (amount to increment/decrement)

                delta_x * transform_scale,
                delta_z * transform_scale,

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

        self.swshi = self.swshi_map[REFS.shader_controls_key]
        self.swshi.np.show()

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        self.swshi.np.hide()

    def go_to_origin(self):

        self.swshi.pm.left = taskbar.pm.left
        self.swshi.pm.top = taskbar.pm.bottom - 20

    def on_mouse_release(self):

        ## if we manage to obtain the mouse position...

        if (mouse_pos := get_mouse_pos()) is not None:

            button_name = taskbar.get_name_of_colliding(*mouse_pos)

            ## set the visualization navigation as the next state
            ## if the mouse pos collides with the respective button

            if button_name == 'visualization_controls':
                self.next_state_name = 'visualization_navigation'

            elif (
                button_name == 'vert_shader_controls'
                and REFS.shader_controls_key == 'frag'
            ):

                self.swshi.np.hide()
                REFS.shader_controls_key = 'vert'
                self.swshi = self.swshi_map[REFS.shader_controls_key]
                self.swshi.np.show()

            elif (
                button_name == 'frag_shader_controls'
                and REFS.shader_controls_key == 'vert'
            ):

                self.swshi.np.hide()
                REFS.shader_controls_key = 'frag'
                self.swshi = self.swshi_map[REFS.shader_controls_key]
                self.swshi.np.show()


    def update(self):

        if self.next_state_name:

            next_state_name = self.next_state_name
            self.next_state_name = ''

            return next_state_name

        ### move text if the wasd keys are pressed

        w, a, s, d = (is_key_pressed(key_name) for key_name in 'wasd')

        key2deltas = self.key_name_to_deltas

        if w and not s:
            move_leaf_nodes(self.swshi.np, *key2deltas['w'])

        elif s and not w:
            move_leaf_nodes(self.swshi.np, *key2deltas['s'])

        if a and not d:
            move_leaf_nodes(self.swshi.np, *key2deltas['a'])

        elif d and not a:
            move_leaf_nodes(self.swshi.np, *key2deltas['d'])
