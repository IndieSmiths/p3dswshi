"""Facility containing bar with buttons to switch between contexts."""

### standard library import
from functools import partialmethod


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..p3dsetup import (
    MONO_SANS_FONT,
    FONT_SCALE,
    base,
    get_mouse_pos,
    gui_anchor_np,
    Layers2D,
)

from ..pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)



class ContextBar:

    def __init__(self):

        np = self.np = gui_anchor_np.attachNewNode('contextbar')
        pm = self.pm = NodePath2DPosManager(np)

        np.set_bin('fixed', Layers2D.FOREGROUND_VISUALS)

        context_osct = (

            OnscreenText(
                parent=np,
                text="Contexts:",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
            )

        )

        context_osct_pm = NodePath2DPosManager(context_osct)

        ###

        buttons_anchor_np = self.buttons_anchor_np = (
            np.attachNewNode("Contextbar buttons anchor")
        )

        buttons_anchor_pm = NodePath2DPosManager(buttons_anchor_np)

        button_texts = (
            "Vertex",
            "Fragment",
            "Visualization",
        )

        button_key_names = self.button_key_names = (
            'vert_shader_context',
            'frag_shader_context',
            'visualization_context',
        )

        pos_managers = self.pos_managers = []

        buttons_data_map = self.buttons_data_map = {}

        for button_text, key_name in zip(button_texts, button_key_names):

            button_anchor = buttons_anchor_np.attachNewNode(key_name)

            for fg, bg in (

                ## normal
                (
                    (.1, .1, .1, 1.),
                    (.8, .8, .8, 1.),
                ),

                ## pressed

                (
                    (.2, .2, .2, 1.),
                    (.5, .5, .5, 1.),
                ),

                ## highlighted

                (
                    (.9, .9, .9, 1.),
                    (.3, .3, 1., 1.),
                ),

            ):

                ost = (

                    OnscreenText(
                        parent=button_anchor,
                        text=button_text,
                        font=MONO_SANS_FONT,
                        scale=FONT_SCALE,
                        pos=(0, -0), # bottomleft
                        fg=fg,
                        bg=bg,
                        align=TextNode.ALeft,
                    )

                )

            pos_manager = NodePath2DPosManager(button_anchor)

            buttons_data_map[key_name] = (
                button_anchor,
                pos_manager,
            )

            pos_managers.append(pos_manager)


        align_relative_to_each_other(
            pos_managers=pos_managers,
            retrieve_pos_from='topright',
            assign_pos_to='topleft',
            offset_pos_by=(10, 0),
        )

        self.highlight_button(button_key_names[1])

        buttons_anchor_pm.midleft = (
            context_osct_pm.right + 10,
            context_osct_pm.centery,
        )

    def highlight_button(self, button_key_name):

        for index, key_name in enumerate(self.button_key_names):

            if button_key_name == key_name:
                break

        for child_index, child in enumerate(self.buttons_anchor_np.children):

            if child_index == index:
                child.children[0].hide()
                child.children[1].hide()
                child.children[2].show()

            else:
                child.children[0].show()
                child.children[1].hide()
                child.children[2].hide()

    highlight_viz_button = (
        partialmethod(highlight_button, 'visualization_context')
    )

    def get_current_context_name(self):

        for child_index, child in enumerate(self.buttons_anchor_np.children):

            if (
                child.children[0].isHidden()
                and child.children[1].isHidden()
                and not child.children[2].isHidden()
            ):
                break

        return self.button_key_names[child_index]

    def press_button(self, button_key_name):

        for index, key_name in enumerate(self.button_key_names):

            if button_key_name == key_name:
                break

        button_np = self.buttons_anchor_np.children[index]

        if not button_np.children[2].isHidden():
            return

        else:

            for child in button_np.children:
                child.hide()

            button_np.children[1].show()

            base.taskMgr.add(self.watch_mouse, "Watch Mouse (contextbar)")


    def get_name_of_colliding(self, x, y, action='release'):

        for key_name, (button_np, pos_manager) in self.buttons_data_map.items():

            if pos_manager.collidepoint(x, y):

                if action == 'release':

                    if button_np.children[1].isHidden():
                        return None

                    self.highlight_button(key_name)

                elif action == 'press':
                    self.press_button(key_name)

                return key_name

    def watch_mouse(self, task):

        ### if mouse is out of screen, task is done
        ###
        ### we just revert the button with the pressed visual
        ### to the normal visual before being done with the task

        if (mouse_pos := get_mouse_pos()) is None:

            for child in self.buttons_anchor_np.children:

                if not child.children[1].isHidden():

                    child.children[1].hide()
                    child.children[0].show()

                    break

            return task.done

        ### if the mouse does not collide with the pressed visual anymore,
        ### the task is done
        ###
        ### we revert the button with the pressed visual to the normal visual
        ### before being done

        pressed_child = None

        for child, pm in (
            zip(self.buttons_anchor_np.children, self.pos_managers)
        ):

            if not child.children[1].isHidden():

                pressed_child = child

                if not pm.collidepoint(*mouse_pos):

                    child.children[1].hide()
                    child.children[0].show()

                    return task.done

        ### if we actually didn't find a pressed visual in the previous
        ### for-loop, it means regardless of whether the mouse collides
        ### with it or not, it was released already, so the task is also
        ### done

        if pressed_child is None:
            return task.done

        ### otherwise, the task goes on
        return task.cont
                


contextbar = ContextBar()
