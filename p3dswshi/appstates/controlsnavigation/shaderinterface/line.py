"""Facility for single line container/manager."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ....p3dsetup.constants import FIXED_WIDTH_FONT

from ....our3rdlibs.pixel2dutils import NodePath2DPosManager



class Line:
    """Container/manager for single line of text measured in pixels."""

    def __init__(self, text2d, text, scale):
        """Instantiate, setup and store OnscreenText object.

        Parameters
        ==========

        text2d (text2d.Text2D instance)
            manager of this line instance; also carries a nodepath to
            use as parent to the OnscreenText instance representing this
            line.
        text (string)
            initial text used.
        scale (number)
            scale for direct.gui.OnscreenText.OnscreenText constructor.
        """

        self.text2d = text2d

        self.osct = (

            OnscreenText(
                parent=text2d.np,
                text=text if text.strip() else '|',
                font=FIXED_WIDTH_FONT,
                fg=(1.,1.,1.,1.),
                shadowOffset=(.09,.09),
                shadow=(.2,.2,.2,1.),
                scale=scale,
                pos=(0, -0), # bottomleft
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        self.pm = NodePath2DPosManager(self.osct)

        if not text.strip():
            self.osct.hide()
