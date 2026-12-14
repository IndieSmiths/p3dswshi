"""Facility with manager/container for multiline text."""

### standard library import
from itertools import chain


### local imports

from ...p3dsetup import FONT_SCALE

from ...pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)

from .glslanalysis import GLSLInfo

from .multilinemanagers import get_proper_manager



class StandinWidgetsShaderInterface:
    """Shader interface with shader text and widgets to control its values.

    Or Stand-in Widgets SHader Interface (swshi, "sushi" in welsh).
    """

    def __init__(self, parent, shader_text):
        """Instantiate and position shader text lines and related widgets.

        Parameters
        ==========
        parent (panda3d.core.NodePath)
            Parent of the node representing the shader interface.
        shader_text (string)
            Text to manage.
        """
        ### nodepath representing this object
        self.np = parent.attachNewNode('shader_interface')

        ### helper object to position shader interface when needed
        self.pm = NodePath2DPosManager(self.np)

        ### create lines representing given text

        ## ensure text is not empty

        if not shader_text:
            shader_text = '/* provided text was an empty string */'

        ## get info on glsl code in order to make sense of it for 02 purposes:
        ##
        ## - for syntax highlighting
        ## - to correctly isolate values and SWI directives pointing to them
        glsl_info = self.glsl_info = GLSLInfo(shader_text)


        ## create lines

        scale = FONT_SCALE

        self.multilines_managers = [

            get_proper_manager(
                swshi=self,
                multilines_datum=multilines_datum,
                scale=scale,
            )

            for multilines_datum in glsl_info.multilines_data

        ]

        for mmgr in self.multilines_managers:

            mmgr.check_indentation()
            mmgr.position_widget()

        mmgrs_pms = self.mmgrs_pms = [mmgr.pm for mmgr in self.multilines_managers]

        align_relative_to_each_other(
            mmgrs_pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -10),
        )

    ### alias __init__ as a set_up method
    set_up = __init__

    def get_shader_text(self):
        """Gather and return shader text from each multiline_managers."""

        return '\n'.join(

            chain.from_iterable(

                mmgr.get_shader_text()
                for mmgr in self.multilines_managers

            )

        )

    def on_mouse_click(self, mouse_pos):

        x, y = mouse_pos

        colliding_mmgr = None

        for mmgr in self.multilines_managers:

            if mmgr.pm.collidepoint(x, y):

                colliding_mmgr = mmgr
                break

        if colliding_mmgr:
            colliding_mmgr.on_mouse_click(mouse_pos)

    def on_mouse_release(self, mouse_pos):

        x, y = mouse_pos

        colliding_mmgr = None

        for mmgr in self.multilines_managers:

            if mmgr.pm.collidepoint(x, y):

                colliding_mmgr = mmgr
                break

        if colliding_mmgr:
            colliding_mmgr.on_mouse_release(mouse_pos)

    def realign(self):

        align_relative_to_each_other(
            self.mmgrs_pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -10),
        )

