"""Facility containing toolbar with common file operations."""

### standard library import
from functools import partial


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..config import REFS

from ..p3dsetup import (
    MONO_SANS_FONT,
    FONT_SCALE,
    Layers2D,
    base,
    get_mouse_pos,
    gui_anchor_np,
)

from ..pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)

from ..slideinsplash import slide_in_splash



class Toolbar:

    def __init__(self):

        np = self.np = gui_anchor_np.attachNewNode("toolbar")
        pm = self.pm = NodePath2DPosManager(np)

        np.set_bin('fixed', Layers2D.FOREGROUND_VISUALS)

        label_osct = (

            OnscreenText(
                parent=np,
                text="Toolbar:",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        label_osct_pm = NodePath2DPosManager(label_osct)

        ###

        buttons_anchor_np = np.attachNewNode("buttons anchor")
        buttons_anchor_pm = NodePath2DPosManager(buttons_anchor_np)

        ###

        button_data_tuples = self.button_data_tuples = []

        for button_text, button_operation in (

            ("Open", open_new_project),
            ("Save", save_current_project),
            ("Save as...", save_current_project_and_changes_as_new_one),
            ("Reload", reload_current_project),
            ("Splash", slide_in_splash.show),
            ("About", show_about_dialog),

        ):

            button_np = (
                buttons_anchor_np.attachNewNode(f"{button_text!r} button")
            )

            button_pm = NodePath2DPosManager(button_np)

            button_data_tuples.append(

                (
                    button_np,
                    button_pm,
                    button_text,
                    button_operation,
                )

            )

            for fg, bg in (

                # normal visual

                (
                    (.1, .1, .1, 1.),
                    (.8, .8, .8, 1.),
                ),

                # pressed visual

                (
                    (.1, .1, .1, 1.),
                    (.6, .6, .6, 1.),
                ),

            ):

                OnscreenText(
                    parent=button_np,
                    text=button_text,
                    font=MONO_SANS_FONT,
                    scale=FONT_SCALE,
                    pos=(0, -0), # bottomleft
                    fg=fg,
                    bg=bg,
                    align=TextNode.ALeft,
                    mayChange=True,
                )

        for np, *_ in button_data_tuples:

            np.setTag('is_pressed', 'False')
            np.children[1].hide()

        align_relative_to_each_other(
            [a_tuple[1] for a_tuple in button_data_tuples],
            retrieve_pos_from='midright',
            assign_pos_to='midleft',
            offset_pos_by=(10, 0),
        )

        buttons_anchor_pm.midleft = (
            label_osct_pm.right + 10,
            label_osct_pm.centery,
        )

    def button_collided(self, x, y, action):

        if action == 'press':

            for np, pm, button_text, _ in self.button_data_tuples:

                if pm.collidepoint(x, y):

                    self.set_watch_pressed_task(
                        np,
                        pm,
                        button_text,
                    )

                    return True

            return False

        elif action == 'release':

            for np, pm, _, button_operation in self.button_data_tuples:

                if (
                    pm.collidepoint(x, y)
                    and np.getTag('is_pressed') == 'True'
                ):

                    np.setTag('is_pressed', 'False')
                    button_operation()

                    return True

            return False

        else:
            raise ValueError(f"{action!r} must be either 'press' or 'release'")

    def set_watch_pressed_task(self, np, pm, name):

        np.setTag('is_pressed', 'True')

        np.children[0].hide()
        np.children[1].show()
        
        base.taskMgr.add(

            partial(self.watch_pressed, (np, pm)),

            f"watch pressed {name} in toolbar",

        )

    def watch_pressed(self, np_pm_pair, task):

        np, pm = np_pm_pair

        if np.getTag('is_pressed') == 'False':

            np.children[0].show()
            np.children[1].hide()

            return task.done

        elif (
            (mouse_pos := get_mouse_pos()) is None
            or not np.hasParent()
            or not pm.collidepoint(*mouse_pos)
        ):

            if np.hasParent():

                np.setTag('is_pressed', 'False')

                np.children[0].show()
                np.children[1].hide()

            return task.done

        return task.cont


###

def open_new_project():

    next_state = REFS.state

    REFS.states.file_browser.request(
        "Select project folder to load its contents",
        on_confirm=REFS.states.shader_controls.load_project,
        on_cancel=lambda: setattr(REFS, 'next_state', next_state),
    )

def save_current_project():
    REFS.states.shader_controls.save()

def save_current_project_and_changes_as_new_one():

    next_state = REFS.state

    REFS.states.file_browser.request(
        "Select new project folder wherein to copy contents",
        on_confirm=REFS.states.shader_controls.save_as,
        on_cancel=lambda: setattr(REFS, 'next_state', next_state),
    )

def reload_current_project():
    REFS.states.shader_controls.check_unsaved_changes_before_reloading()


_ABOUT_MESSAGE = (
    "p3dswshi (\"Panda3D's sushi\" - Stand-in Widgets SHader Interface):"
    " software created by Kennedy Richard S. Guerra (kennedyrichard.com)"
    " as part of the Indie Smiths project (really just a fancy name for the"
    " collection of his open-source projects). No GenAI/LLMs used."
    " Repository: https://github.com/IndieSmiths/p3dswshi"
)

def show_about_dialog():

    next_state = REFS.state

    def func(_):

        ### set current state as the next one when one of the dialog buttons
        ### is pressed or the dialog is dismissed
        REFS.next_state = next_state

    ###

    REFS.states.dialog_manager.request(

        value_receiver_func = func,

        message=_ABOUT_MESSAGE,
        dismissable=True,

    )

###

toolbar = Toolbar()
