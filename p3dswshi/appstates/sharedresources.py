"""Facility containing resources shared among app states."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..p3dsetup.constants import gui_anchor_np

from ..our3rdlibs.pixel2dutils import NodePath2DPosManager




def _get_left_column_buttons():

    y = -30

    button_texts = ("Shader Controls", "Visualization Controls")
    button_key_names = ('shader_controls', 'visualization_controls')

    buttons_data_map = {}

    for index, (button_text, key_name) in (
        enumerate(zip(button_texts, button_key_names))
    ):

        ost = (

            OnscreenText(
                parent=gui_anchor_np,
                text=button_text,
                scale=20,
                pos=(0, -0),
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

        ## must get width before rotating, since that'll make the
        ## width change
        width = pos_manager.width

        ost.set_pos(10, 0, y)
        ost.set_hpr(0, 0, 90)

        y -= width + 20 # 20 is some padding


    return buttons_data_map


buttons_data_map = _get_left_column_buttons()
