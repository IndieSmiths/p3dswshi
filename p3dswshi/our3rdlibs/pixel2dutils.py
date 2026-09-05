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


def get_size(bounds):
    """Return (width, height) tuple for given nodepath bounds.

    You can get such bounds from panda3d.core.NodePath.getTightBounds(),
    but make sure to check if it is not None first.

    Parameters
    ==========
    bounds (2-tuple of panda3d.core.LPoint3f)
        Can be obtained from panda3d.core.NodePath.getTightBounds(),
        which returns either that tuple or None (when the nodepath
        has no volume/area)
    """

    (
        (x1, _, z1), # bottomleft
        (x2, _, z2), # topright
    ) = bounds

    return (
        x2 - x1, # width
        z2 - z1, # height
    )
