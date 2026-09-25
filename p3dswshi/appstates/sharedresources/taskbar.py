"""Facility containing resources shared among app states."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ...p3dsetup.constants import gui_anchor_np, Layers2D

from ...our3rdlibs.pixel2dutils import (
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

        button_key_names = (
            'vert_shader_controls',
            'frag_shader_controls',
            'visualization_controls',
        )

        pos_managers = self.pos_managers = []

        buttons_data_map = self.buttons_data_map = {}

        for button_text, key_name in zip(button_texts, button_key_names):

            ost = (

                OnscreenText(
                    parent=taskbar_np,
                    text=button_text,
                    scale=20,
                    pos=(0, -0), # bottomleft
                    fg=(.1, .1, .1, 1.),
                    bg=(.8, .8, .8, 1.),
                    align=TextNode.ALeft,
                )

            )

            pos_manager = NodePath2DPosManager(ost)

            buttons_data_map[key_name] = (
                ost,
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

    def get_name_of_colliding(self, x, y):

        for key_name, (_, pos_manager) in self.buttons_data_map.items():

            if pos_manager.collidepoint(x, y):
                return key_name


taskbar = TaskBar()
