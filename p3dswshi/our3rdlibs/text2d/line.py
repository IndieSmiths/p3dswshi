"""Facility for single line container/manager."""

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local import
from ...p3dsetup.constants import FIXED_WIDTH_FONT



class Line:
    """Container/manager for single line of text measured in pixels."""

    def __init__(self, text2d, text, bottomleft, scale):
        """Instantiate, setup and store OnscreenText object.

        Parameters

        text2d (text2d.Text2D instance)
            manager of this line instance; also carries a nodepath to
            use as parent to the OnscreenText instance representing this
            line.
        text (string)
            initial text used.
        """

        self.text2d = text2d

        self.osct = (

            OnscreenText(
                parent=text2d.np,
                text=text,
                font=FIXED_WIDTH_FONT,
                fg=(1.,1.,1.,1.),
                shadowOffset=(.09,.09),
                shadow=(.2,.2,.2,1.),
                scale=scale,
                pos=bottomleft,
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

#        bounds = self.osct.getTightBounds()
#
#        if bounds is not None:
#
#            (
#                (x1, _, z1), (x2, _, z2)
#            ) = bottomleft, topright = bounds
#
#            width = x2 - x1
#            height = z2 - z1
#            print(width, height)
