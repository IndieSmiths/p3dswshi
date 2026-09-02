"""Facility with manager/container for multiline text."""

### local import
from .line import Line



class Text2D:
    """Manager/container for multiline text measured in pixels."""

    def __init__(self, parent, text):
        """Instantiate and position text lines.

        Parameters
        ==========
        parent (panda3d.core.NodePath)
            Parent of the node representing the 2D text.
        text (string)
            Text to manage.
        """
        ### nodepath representing this object
        self.np = parent.attachNewNode('text2d')

        ### create lines representing given text

        ## ensure text is not empty

        if not text:
            text = '(provided text was an empty string)'


        ## create lines

        scale = 20

        self.lines = [

            Line(
                self,
                text=line_text,
                bottomleft=(0, -(line_number * scale)),
                scale=scale,
            )

            for line_number, line_text in enumerate(text.splitlines(), start=1)

        ]
