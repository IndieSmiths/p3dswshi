"""Facility with state where users navigate controls (text and widgets)."""

### standard library imports

from functools import partial

from pathlib import Path

from runpy import run_path

from shutil import copytree


### third-party imports
from panda3d.core import Shader, LVecBase2d


### local imports

from ..config import REFS, SOURCE_DIR

from ..p3dsetup import (
    base,
    are_there_unsaved_changes,
    indicate_saved_changes,
    set_window_title,
    gui_anchor_np,
    is_key_pressed,
    get_mouse_pos,
    Layers2D,
    FONT_SCALE,
)


from ..pixel2dnputils.posmgmt import move_leaf_nodes

from ..sharedresources import toolbar, contextbar

from ..slideinnotifsystem import show_slide_in_notification

from .shaderinterface import StandinWidgetsShaderInterface



class ShaderControlsState:
    """State where users navigate shader text and interact w/ widgets."""

    def __init__(self):

        self.swshi_map = {}
        self.total_delta = LVecBase2d(0, 0)

        self.perform_project_loading_setups()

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
        self.event_handler_map = {

            'home': self.go_to_origin,
            'tab': self.set_viznav_as_next_state,
            'mouse1-up': self.on_mouse_release,
            'mouse1': self.on_mouse_click,
            'escape': base.userExit,

        }

    def perform_project_loading_setups(self):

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
        show_slide_in_notification(f"Loaded {project_name!r} project")

        ###
        self.update_shader_visualization()

    def build_interface(self):

        ### instantiate viz manager

        try:

            viz_manager = (
                run_path(REFS.project_path / 'vizmanager.py')['VizManager']()
            )

        except Exception as err:

            def func(_):
                REFS.next_state = self

            message_prefix = "Error when instantiating/setting up viz manager"

            error_message = str(err)

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message=f"{message_prefix}: {error_message}.",
                dismissable=True,

            )

            return

        ### instantiate shader interfaces, populating the corresponding map

        _temp_swshi_map = {}

        for key_name, path in (
            ('vert', get_vertex_shader_path(REFS.project_path)),
            ('frag', get_fragment_shader_path(REFS.project_path))
        ):


            setattr(REFS, f'{key_name}_shader_path', path)

            _temp_swshi_map[key_name] = (

                StandinWidgetsShaderInterface(

                    parent=gui_anchor_np,
                    shader_text=path.read_text(encoding='utf-8'),

                )

            )

        ###

        for swshi in _temp_swshi_map.values():

            swshi.pm.left = contextbar.pm.left
            swshi.pm.top = contextbar.pm.bottom - FONT_SCALE

            swshi.np.set_bin('fixed', Layers2D.SWSHI)
            swshi.np.hide()

        ### clean up previous viz manager if there is one

        if hasattr(REFS, 'viz_manager'):

            REFS.viz_manager.tear_down()
            del REFS.viz_manager

        ### reference viz manager and perform its setups

        REFS.viz_manager = viz_manager
        viz_manager.set_up()

        ### clean up swshi map

        for swshi in self.swshi_map.values():

            # XXX implement tear_down() method to perform all the cleanup needed
            #swshi.tear_down()
            swshi.np.detachNode()

        self.swshi_map.clear()
        self.swshi_map.update(_temp_swshi_map)

        ###
        self.swshi = self.swshi_map[REFS.shader_controls_key]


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

            if button_name == 'visualization_context':
                REFS.next_state = REFS.states.viz_navigation

            ## otherwise switch to one of the existing shader interfaces
            ## (vertex or fragment), according to the button that collides

            elif (
                button_name == 'vert_shader_context'
                and REFS.shader_controls_key == 'frag'
            ):

                self.swshi.np.hide()
                REFS.shader_controls_key = 'vert'
                self.swshi = self.swshi_map[REFS.shader_controls_key]
                self.swshi.np.show()

            elif (
                button_name == 'frag_shader_context'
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

    def load_project(self, path_selection):

        if len(path_selection) != 1:
            
            def func(_):
                REFS.next_state = self

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message="You must select only a single project folder.",
                dismissable=True,

            )

            return

        path = path_selection[0]

        if not path.is_dir():
            
            def func(_):
                REFS.next_state = self

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message="Selected path must be folder.",
                dismissable=True,

            )

            return

        for shader_getter_func in (
            get_vertex_shader_path,
            get_fragment_shader_path,
        ):

            try:
                shader_getter_func(path)

            except FileNotFoundError as err:

                def func(_):
                    REFS.next_state = self

                error_message = str(err)

                REFS.states.dialog_manager.request(

                    value_receiver_func = func,

                    message=f"File not found: {error_message}.",
                    dismissable=True,

                )

                return

        ###

        REFS.project_path = path
        self.perform_project_loading_setups()

        REFS.next_state = self

    def save(self):

        ### if there are no unsaved changes, there's no point in proceeding,
        ### so we just notify it return

        if not are_there_unsaved_changes():

            show_slide_in_notification(
                "Didn't need to save since there are no unsaved changes."
            )

            return

        ### if project is within the source we assume it is a project sample,
        ### so we don't allow it to be changed (saved)

        if SOURCE_DIR in set(REFS.project_path.parents):

            def func(_):
                REFS.next_state = self

            message = (
                "The current project loaded is a sample project."
                " You can't save changes made on sample projects. Instead,"
                " use \"Save as...\" to copy this sample project and changes"
                " made so far to another location. This way you'll be able"
                " to save the changes directly."
            )

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message=message,
                dismissable=True,

            )

            return

        ### otherwise, save contents on shader files

        for key_name in ('vert', 'frag'):

            (

                getattr(

                    REFS,
                    f'{key_name}_shader_path',

                ).write_text(

                    self.swshi_map[key_name].get_shader_text(),
                    encoding='utf-8',

                )

            )

        ### indicate the absence of unsaved changes
        indicate_saved_changes()

    def save_as(self, path_selection):

        if len(path_selection) != 1:
            
            def func(_):
                REFS.next_state = self

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message="You must select only a single project folder.",
                dismissable=True,

            )

            return

        ### try creating the dir

        path = path_selection[0]

        if not path.exists():

            try:
                path.mkdir()

            except Exception as err:

                def func(_):
                    REFS.next_state = self

                path_str = str(path.absolute())

                error_prefix = (
                    f"Error while trying to create {path_str} folder"
                )

                error_message = str(err)

                REFS.states.dialog_manager.request(

                    value_receiver_func = func,

                    message=f"{error_prefix}: {error_message}",
                    dismissable=True,

                )

                return

        elif path.is_file():

            def func(_):
                REFS.next_state = self

            message = (
                "Given path points to an existing file (must use a folder)"
            )

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message=message,
                dismissable=True,

            )

            return

        ### otherwise we have an existing folder, so we can finally
        ### try copying the content/changes into it

        try:

            copytree(
                REFS.project_path,
                path,
                dirs_exist_ok=True,
            )

        except Exception as err:

            def func(_):
                REFS.next_state = self

            project_path_str = str(REFS.project_path.absolute())
            path_str = str(path.absolute())

            error_prefix = (
                f"Error while trying to copy {project_path_str} folder"
                f" into {path_str}"
            )

            error_message = str(err)

            REFS.states.dialog_manager.request(

                value_receiver_func = func,

                message=f"{error_prefix}: {error_message}",
                dismissable=True,

            )

            return

        ### now that the contents were copied, we copy the changes made via
        ### widget if there are unsaved changes

        if are_there_unsaved_changes():

            for key_name in ('vert', 'frag'):

                get_shader_path(

                    extension=f'.{key_name}',
                    project_path=path,

                ).write_text(

                    self.swshi_map[key_name].get_shader_text(),
                    encoding='utf-8',

                )

            ### indicate the absence of unsaved changes
            indicate_saved_changes()

        ###

        REFS.project_path = path
        self.perform_project_loading_setups()

        REFS.next_state = self

    def check_unsaved_changes_before_reloading(self):

        ### if there are unsaved changes, ask user via dialog whether to
        ### proceed or not

        if are_there_unsaved_changes():

            REFS.states.dialog_manager.request(

                value_receiver_func = self.reload_if_user_confirms,

                message="There are unsaved changes. Want to reload anyway?",
                buttons=(
                    ("Yes, reload.", True),
                    ("No, cancel reloading", False),
                ),
                dismissable=True,

            )

        else:
            self.reload()

    def reload_if_user_confirms(self, must_reload):

        if must_reload:

            ### load everything again
            self.perform_project_loading_setups()

        ### set next state based on highlighted context button

        REFS.next_state = (

            REFS.states.viz_navigation

            if (
                contextbar
                .get_current_context_name()
                == 'visualization_context'
            )

            else REFS.states.shader_controls

        )

    def reload(self):

        ### load everything again
        self.perform_project_loading_setups()

        ### perform additional setups depending on whether we are
        ### or not showing shader controls/context

        if REFS.state is self:

            self.swshi = self.swshi_map[REFS.shader_controls_key]
            self.swshi.np.show()

        else:
            REFS.next_state = REFS.states.viz_navigation


### utility function

def get_shader_path(extension, project_path):

    double_extension = [extension, '.glsl']

    for path in project_path.iterdir():

        if path.suffix.lower() == extension:
            return path

        elif (
            [suffix.lower() for suffix in path.suffixes[-2:]]
            == double_extension
        ):
            return path

    raise FileNotFoundError(f"{extension} shader file not found")

get_vertex_shader_path = partial(get_shader_path, '.vert')
get_fragment_shader_path = partial(get_shader_path, '.frag')
