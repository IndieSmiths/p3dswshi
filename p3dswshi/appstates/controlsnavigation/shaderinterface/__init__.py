"""Facility with manager/container for multiline text."""

### local imports

from ....our3rdlibs.pixel2dutils import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)

from .glslanalysis import GLSLInfo

from .line import Line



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

        scale = 20

        self.lines = [

            Line(
                swshi=self,
                line_info=line_info,
                scale=scale,
            )

            for line_info in glsl_info.lines_info

        ]

        line_pms = self.line_pms = [line.pm for line in self.lines]

        align_relative_to_each_other(
            line_pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, -10),
        )

        for line in self.lines:
            line.check_indentation()
