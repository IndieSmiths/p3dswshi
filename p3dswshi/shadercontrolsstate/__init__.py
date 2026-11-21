"""Facility with state where users navigate controls (text and widgets)."""

### third-party import
from panda3d.core import Shader


### local imports

from ..config import REFS, EXAMPLES_DIR

from ..p3dsetup import (
    base,
    gui_anchor_np,
    is_key_pressed,
    get_mouse_pos,
    Layers2D,
    FONT_SCALE,
)

from ..pixel2dnputils.posmgmt import move_leaf_nodes

from ..sharedresources import toolbar, contextbar

from .shaderinterface import StandinWidgetsShaderInterface



class ShaderControlsState:
    """State where users navigate shader text and interact w/ widgets."""

    def __init__(self):

        self.next_state = None

        vignette_example_dir = EXAMPLES_DIR / 'vignette' 

        swshi_map = self.swshi_map = {

            key_name: (

                StandinWidgetsShaderInterface(

                    parent=gui_anchor_np,
                    shader_text=(

                        (
                            vignette_example_dir / f'{key_name}.{key_name}'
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

            swshi.pm.left = contextbar.pm.left
            swshi.pm.top = contextbar.pm.bottom - FONT_SCALE

            swshi.np.set_bin('fixed', int(Layers2D.SWSHI))
            swshi.np.hide()

        ###

        transform_scale = FONT_SCALE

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
            'tab': self.set_viznav_as_next_state,
            'mouse1-up': self.on_mouse_release,
            'mouse1': self.on_mouse_click,
            'escape': base.userExit,
            'f': self.check_file_browser,
            'f1': self.check_dialog_manager,

        }

        ###
        self.update_shader_visualization()

    def update_shader_visualization(self):

        REFS.viz_manager.set_shader(

            Shader.make(
                Shader.SL_GLSL,
                vertex=self.swshi_map['vert'].get_shader_text(),
                fragment=self.swshi_map['frag'].get_shader_text(),
            )

        )

    def hide_swshis(self):

        for swshi in self.swshi_map.values():
            swshi.np.hide()

    def set_viznav_as_next_state(self):
        self.next_state = REFS.states.viz_navigation

    def enter(self):

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

        self.swshi = self.swshi_map[REFS.shader_controls_key]
        self.swshi.np.show()

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def go_to_origin(self):

        self.swshi.pm.left = contextbar.pm.left
        self.swshi.pm.top = contextbar.pm.bottom - FONT_SCALE

    def on_mouse_click(self):

        ### return earler if we do not manage to obtain the mouse position
        if (mouse_pos := get_mouse_pos()) is None: return

        ### if mouse collides with a button from toolbar

        elif toolbar.button_collided(*mouse_pos, action='press'):
            pass

        ### if mouse collides with a button from contextbar...

        elif (
            button_name
            := contextbar.get_name_of_colliding(*mouse_pos, action='press')
        ):
            pass


        ### otherwise see if the click targeted one of the shader
        ### interface elements...

        else:
            self.swshi.on_mouse_click(mouse_pos)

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

            ## set the visualization navigation as the next state
            ## if the mouse pos collides with the respective button

            if button_name == 'visualization_controls':
                self.next_state = REFS.states.viz_navigation

            ## otherwise switch to one of the existing shader interfaces
            ## (vertex or fragment), according to the button that collides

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

        ### otherwise see if the release targeted one of the shader
        ### interface elements...

        else:
            self.swshi.on_mouse_release(mouse_pos)

    def update(self):

        if self.next_state:

            REFS.next_state = self.next_state
            self.next_state = None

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

    def check_file_browser(self):

        fb = REFS.states.file_browser

        fb.prepare(
            on_confirm=lambda value: (print(value), setattr(REFS, 'next_state', self)),
            on_cancel=lambda: setattr(REFS, 'next_state', self),
        )

        self.next_state = fb

    def check_dialog_manager(self):

        dm = REFS.states.dialog_manager

        def func(value):

            print(value)
            REFS.next_state = self

        dm.prepare(
            value_receiver_func = func,
            message="This is a very important message!",
            buttons=(
                ("Ok", True),
                ("Cancel", False),
            ),
        )

        self.next_state = dm
