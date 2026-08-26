
### local imports

from ..p3dsetup.constants import gui_anchor

from .line import Line



class Text2D:
    """Manager/container for multiline text measured in pixels."""

    def __init__(self, text):
        """Instantiate and position text lines.

        Parameters
        ==========
        text (string)
            Text to manage.
        """
        ### nodepath representing this object
        self.np = gui_anchor.attachNewNode('text2d')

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
                bottomleft=(10, -(line_number * scale)),
                scale=scale,
            )

            for line_number, line_text in enumerate(text.splitlines(), start=1)

        ]
