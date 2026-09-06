"""Facility for utilities related to nodepaths residing on base.pixel2d.

The base.pixel2d node has its own properties. Here you'll find an assortment
of tools that take it into account, and which are applied to nodepaths
attached to pixel2d.
"""



class NodePath2DPosManager:
    """Provides useful properties to manage a nodepath's 2D position."""

    def __init__(self, np):
        """Store references to given nodepath and some of its methods.

        Parameters
        ==========
        np (panda3d.core.NodePath)
            nodepath to manage.
        """
        self.np = np
        self.gtb = np.getTightBounds

    ### size-related properties (only getters)

    @property
    def size(self):

        (
            (left, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (
            right - left, # width
            top - bottom, # height
        )

    @property
    def width(self):

        (
            (left, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return right - left

    @property
    def height(self):

        (
            (_, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return top - bottom


    ### pos-related properties (getters and setters)

    @property
    def top(self):

        (
            (_, _, _), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return top

    @property
    def bottom(self):

        (
            (_, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return bottom

    @property
    def left(self):

        (
            (left, _, _), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return left

    @property
    def right(self):

        (
            (_, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return right

    @property
    def center(self):

        (
            (left, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (
            left + ((right - left) / 2), # centerx
            top - ((top - bottom) / 2), # centery
        )

    @property
    def centerx(self):

        (
            (left, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return left + ((right - left) / 2)

    @property
    def centery(self):

        (
            (_, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return top - ((top - bottom) / 2)

    @property
    def midleft(self):

        (
            (left, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return (
            left,
            top - ((top - bottom) / 2), # centery
        )

    @property
    def midright(self):

        (
            (_, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (
            right,
            top - ((top - bottom) / 2), # centery
        )

    @property
    def midtop(self):

        (
            (left, _, _), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (
            left + ((right - left) / 2), # centerx
            top,
        )

    @property
    def midbottom(self):

        (
            (left, _, bottom), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return (
            left + ((right - left) / 2), # centerx
            bottom,
        )

    @property
    def bottomleft(self):

        (
            (left, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return (left, bottom)

    @property
    def topright(self):

        (
            (_, _, _), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (right, top)

    @property
    def bottomright(self):

        (
            (_, _, bottom), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return (right, bottom)

    @property
    def topleft(self):

        (
            (left, _,_), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return (left, top)

    ### other methods

    def collidepoint(self, x, y):
        """Return whether point (x, y) is within boundaries."""

        (
            (left, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (
            left <= x <= right
            and top >= y >= bottom
        )



### utility functions for manipulating pos managers

def align_relative_to_each_other(
    pos_managers,
    retrieve_pos_from='topright',
    assign_pos_to='topleft',
    offset_pos_by=(0, 0),
):

    if len(pos_managers) < 2: return

    current, *rest = pos_managers

    pos = getattr(current, retrieve_pos_from)

    for current in rest:

        setattr(

            current,
            assign_pos_to,

            [
                pos_component + offset_component
                for pos_component, offset_component in zip(pos, offset)
            ],

        )

        pos = getattr(current, retrieve_pos_from)
