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

    @top.setter
    def top(self, value):

        (
            (_, _, _), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        diff = value - top

        self.np.set_z(self.np, diff)

    @property
    def bottom(self):

        (
            (_, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return bottom

    @bottom.setter
    def bottom(self, value):

        (
            (_, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        diff = value - bottom

        self.np.set_z(self.np, diff)

    @property
    def left(self):

        (
            (left, _, _), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return left

    @left.setter
    def left(self, value):

        (
            (left, _, _), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        diff = value - left

        self.np.set_x(self.np, diff)

    @property
    def right(self):

        (
            (_, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return right

    @right.setter
    def right(self, value):

        (
            (_, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        diff = value - right

        self.np.set_x(self.np, diff)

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

    @center.setter
    def center(self, value):

        (
            (left, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        center = (
            left + ((right - left) / 2), # centerx
            top - ((top - bottom) / 2), # centery
        )

        x_diff, z_diff = (a - b for a, b in zip(value, center))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

    @property
    def centerx(self):

        (
            (left, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return left + ((right - left) / 2)

    @centerx.setter
    def centerx(self, value):

        (
            (left, _, _), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        centerx = left + ((right - left) / 2)
        diff = value - centerx

        self.np.set_x(self.np, diff)

    @property
    def centery(self):

        (
            (_, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return top - ((top - bottom) / 2)

    @centery.setter
    def centery(self, value):

        (
            (_, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        centery = top - ((top - bottom) / 2)
        diff = value - centery

        self.np.set_z(self.np, diff)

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

    @midleft.setter
    def midleft(self, value):

        (
            (left, _, bottom), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        midleft = (
            left,
            top - ((top - bottom) / 2), # centery
        )

        x_diff, z_diff = (a - b for a, b in zip(value, midleft))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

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

    @midright.setter
    def midright(self, value):

        (
            (_, _, bottom), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        midright = (
            right,
            top - ((top - bottom) / 2), # centery
        )

        x_diff, z_diff = (a - b for a, b in zip(value, midright))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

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

    @midtop.setter
    def midtop(self, value):

        (
            (left, _, _), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        midtop = (
            left + ((right - left) / 2), # centerx
            top,
        )

        x_diff, z_diff = (a - b for a, b in zip(value, midtop))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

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

    @midbottom.setter
    def midbottom(self, value):

        (
            (left, _, bottom), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        midbottom = (
            left + ((right - left) / 2), # centerx
            bottom,
        )

        x_diff, z_diff = (a - b for a, b in zip(value, midbottom))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

    @property
    def bottomleft(self):

        (
            (left, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        return (left, bottom)

    @bottomleft.setter
    def bottomleft(self, value):

        (
            (left, _, bottom), # bottomleft
            (_, _, _), # topright
        ) = self.gtb()

        bottomleft = (left, bottom)

        x_diff, z_diff = (a - b for a, b in zip(value, bottomleft))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

    @property
    def topright(self):

        (
            (_, _, _), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        return (right, top)

    @topright.setter
    def topright(self, value):

        (
            (_, _, _), # bottomleft
            (right, _, top), # topright
        ) = self.gtb()

        topright = (right, top)

        x_diff, z_diff = (a - b for a, b in zip(value, topright))

    @property
    def bottomright(self):

        (
            (_, _, bottom), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        return (right, bottom)

    @bottomright.setter
    def bottomright(self, value):

        (
            (_, _, bottom), # bottomleft
            (right, _, _), # topright
        ) = self.gtb()

        bottomright = (right, bottom)

        x_diff, z_diff = (a - b for a, b in zip(value, bottomright))

        self.np.set_pos(self.np, x_diff, 0, z_diff)

    @property
    def topleft(self):

        (
            (left, _,_), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        return (left, top)

    @topleft.setter
    def topleft(self, value):

        (
            (left, _,_), # bottomleft
            (_, _, top), # topright
        ) = self.gtb()

        topleft = (left, top)

        x_diff, z_diff = (a - b for a, b in zip(value, topleft))

        self.np.set_pos(self.np, x_diff, 0, z_diff)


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

    def move_children_as_a_whole(self, pos_name, value):

        np = self.np

        current_pos = getattr(self, pos_name)

        x_diff, z_diff = (a - b for a, b in zip(value, current_pos))

        for child in np.get_children():
            child.set_pos(child, x_diff, 0, z_diff)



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
                for pos_component, offset_component in zip(pos, offset_pos_by)
            ],

        )

        pos = getattr(current, retrieve_pos_from)
