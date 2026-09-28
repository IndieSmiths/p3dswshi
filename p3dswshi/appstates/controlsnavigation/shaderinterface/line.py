"""Facility for single line container/manager."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ....p3dsetup.constants import FIXED_WIDTH_FONT

from ....our3rdlibs.pixel2dutils import NodePath2DPosManager



CHAR_WIDTH_MAP = {}

def _get_char_width(scale):


class Line:
    """Container/manager for single line of text measured in pixels."""

    _char_width_map = {}

    def __init__(self, swshi, lines_info, scale):
        """Instantiate, setup and store OnscreenText object.

        Parameters
        ==========

        swshi (StandinWidgetsShaderInterface instance)
            manager of this line instance; also carries a nodepath to
            use as parent to the OnscreenText instance representing this
            line.
        lines_info (string)
            initial text used.
        scale (number)
            scale for direct.gui.OnscreenText.OnscreenText constructor.
        """

        self.swshi = swshi
        self.scale = scale

        self.char_width = self.calculate_char_width()

        get_onscreen_text = self.get_onscreen_text

        if isinstance(lines_info, str):

            text = self.text = lines_info

            text_for_osct = lines_info if lines_info.strip() else '|'

            self.content = (

                get_onscreen_text(
                    text_for_osct,
                    mayChange=False,
                    parent=self.swshi.np,
                )

            )

        elif isinstance(lines_info, tuple):

            (

                text_slices,
                standin_slice_index,
                standin_widget_name,
                sw_kwargs,

            ) = lines_info

            self.standin_slice_index = standin_slice_index

            text = ''.join(text_slices)

            content_anchor = self.content = swshi.np.attachNewNode('content')

            for index, text_slice in enumerate(text_slices):

                mayChange = True if index == standin_slice_index else False

                get_onscreen_text(
                    text_slice,
                    mayChange=mayChange,
                    parent=content_anchor,
                )

        self.pm = NodePath2DPosManager(self.content)

        if not text.strip():
            self.content.hide()

    def calculate_char_width(self):

        cwm = _char_width_map
        key = (FIXED_WIDTH_FONT, self.scale)

        if key not in cwm:

            width_of_one = self.get_onscreen_text('_')
            width_of_two = self.get_onscreen_text('__')

            cwm[key] = width_of_two - width_of_one

        return cwm[key]


    def get_onscreen_text(self, text, mayChange=False, parent=None):

        osct = (

            OnscreenText(
                text=text,
                font=FIXED_WIDTH_FONT,
                fg=(1.,1.,1.,1.),
                shadowOffset=(.09,.09),
                shadow=(.2,.2,.2,1.),
                scale=self.scale,
                pos=(0, -0), # bottomleft
                align=TextNode.ALeft,
                mayChange=mayChange,
            )

        )

        if parent is not None:
            parent.attachNewNode(osct)

        return osct
