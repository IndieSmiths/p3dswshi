"""Facility with state where users navigate controls (text and widgets)."""

### standard library imports

from functools import partialmethod

from pathlib import Path


### third-party imports
from panda3d.core import Shader, LVecBase2d


### local imports

from ..config import REFS

from ..p3dsetup import (
    base,
    set_window_title,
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

        self.total_delta = LVecBase2d(0, 0)

        self.build_interface()

        ###

        ppath = REFS.project_path

        project_name = ppath.name

        path_str = (
            str(ppath.absolute()).replace(str(Path.home()), '~')
            if Path.home() in [item.absolute() for item in ppath.parents]
            else str(ppath)
        )

        set_window_title(f"{project_name} ({path_str}) - p3dswshi")

        ###

        transform_scale = FONT_SCALE

        self.key_name_pairs_to_deltas = {

            key_name_pair: (

                LVecBase2d(

                    ## deltas (amount to increment/decrement)

                    delta_x * transform_scale,
                    delta_z * transform_scale,

                )

            )

            for key_name_pair, (delta_x, delta_z) in zip(

                (
                    ('w', 'arrow_up'),
                    ('a', 'arrow_left'),
                    ('s', 'arrow_down'),
                    ('d', 'arrow_right'),
                ),

                (
                    (0, -1),
                    (1, 0),
                    (0, 1),
                    (-1, 0),
                ),

            )

        }


        ###
        self.update_shader_visualization()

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

    def build_interface(self):

        swshi_map = self.swshi_map = {

            key_name: (

                StandinWidgetsShaderInterface(

                    parent=gui_anchor_np,
                    shader_text=(

                        (
                            path
                        ).read_text(encoding='utf-8')

                    ),

                )

            )

            for key_name, path in (
                ('vert', self.get_vertex_shader_path()),
                ('frag', self.get_fragment_shader_path())
            )

        }

        ###

        for swshi in swshi_map.values():

            swshi.pm.left = contextbar.pm.left
            swshi.pm.top = contextbar.pm.bottom - FONT_SCALE

            swshi.np.set_bin('fixed', int(Layers2D.SWSHI))
            swshi.np.hide()

        ###
        self.swshi = swshi_map[REFS.shader_controls_key]

    def get_shader_path(self, extension):

        double_extension = [extension, '.glsl']

        for path in REFS.project_path.iterdir():

            if path.suffix.lower() == extension:
                return path

            elif (
                [suffix.lower() for suffix in path.suffixes[-2:]]
                == double_extension
            ):
                return path

        raise FileNotFoundError(f"{extension} shader file not found")

    get_vertex_shader_path = partialmethod(get_shader_path, '.vert')
    get_fragment_shader_path = partialmethod(get_shader_path, '.frag')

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

        REFS.next_state = REFS.states.viz_navigation
        contextbar.highlight_viz_button()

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
                REFS.next_state = REFS.states.viz_navigation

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

        if REFS.next_state:
            return

        ### move text if the wasd or arrow keys are pressed

        total_delta = self.total_delta
        total_delta.set(0, 0)

        for (key_name_a, key_name_b), delta in (
            self.key_name_pairs_to_deltas.items()
        ):

            if is_key_pressed(key_name_a) or is_key_pressed(key_name_b):
                total_delta += delta


        x, z = total_delta.getX(), total_delta.getY()

        if x or z:
            move_leaf_nodes(self.swshi.np, x, z)

    def check_file_browser(self):

        REFS.states.file_browser.request(
            "user instructions",
            on_confirm=lambda value: (print(value), setattr(REFS, 'next_state', self)),
            on_cancel=lambda: setattr(REFS, 'next_state', self),
        )

    def check_dialog_manager(self):

        def func(value):

            print(value)
            REFS.next_state = self

        REFS.states.dialog_manager.request(
            value_receiver_func = func,
            message="This is a very important message!",
            buttons=(
                ("Ok", True),
                ("Cancel", False),
            ),
            dismissable=True,
        )
