"""Facility containing resources shared among app states."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..p3dsetup import gui_anchor_np, Layers2D

from ..our3rdlibs.pixel2dutils import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)



class TaskBar:

    def __init__(self):

        taskbar_np = self.np = gui_anchor_np.attachNewNode('taskbar')
        taskbar_pm = self.pm = NodePath2DPosManager(taskbar_np)

        taskbar_np.set_bin('fixed', int(Layers2D.TWO))

        button_texts = (
            "Vertex Shader Controls",
            "Fragment Shader Controls",
            "Visualization Controls",
        )

        button_key_names = self.button_key_names = (
            'vert_shader_controls',
            'frag_shader_controls',
            'visualization_controls',
        )

        pos_managers = self.pos_managers = []

        buttons_data_map = self.buttons_data_map = {}

        for button_text, key_name in zip(button_texts, button_key_names):

            button_anchor = taskbar_np.attachNewNode(key_name)

            for fg, bg in (

                (
                    (.1, .1, .1, 1.),
                    (.8, .8, .8, 1.),
                ),

                (
                    (.9, .9, .9, 1.),
                    (.3, .3, 1., 1.),
                ),

            ):

                ost = (

                    OnscreenText(
                        parent=button_anchor,
                        text=button_text,
                        scale=20,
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

        taskbar_pm.topleft = (10, -10)

        self.highlight_button(button_key_names[1])

    def highlight_button(self, button_key_name):

        for index, key_name in enumerate(self.button_key_names):

            if button_key_name == key_name:
                break

        for child_index, child in enumerate(self.np.children):

            if child_index == index:
                child.children[1].show()
                child.children[0].hide()

            else:
                child.children[0].show()
                child.children[1].hide()

    def get_name_of_colliding(self, x, y):

        for key_name, (_, pos_manager) in self.buttons_data_map.items():

            if pos_manager.collidepoint(x, y):

                self.highlight_button(key_name)
                return key_name


taskbar = TaskBar()
