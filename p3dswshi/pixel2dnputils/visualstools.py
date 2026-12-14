"""Facility for visuals-related general purpose tools."""

### third-party import
from panda3d.core import PNMImage


### local imports

from ..ourstdlibs.factorydict import FactoryDict

from .visualsmgmt import NodePath2DVisualsManager



def draw_border(pnm_img, color):

    w, h = pnm_img.size

    set_xel = pnm_img.setXel

    r, g, b = color

    top = left = 0
    bottom, right = h-1, w-1

    for i in range(w):

        set_xel(i, top, r, g, b)
        set_xel(i, bottom, r, g, b)

    for i in range(h):

        set_xel(left, i, r, g, b)
        set_xel(right, i, r, g, b)


def _get_panel_bg_np_getter(args):
    """Returns a nodepath getter function for bg panels of given size."""

    width, height, color = args

    img = PNMImage(width, height)
    img.fill(*color)
    draw_border(img, (.0, .0, .0))

    return NodePath2DVisualsManager(img).get_new_nodepath


PANEL_BG_NP_GETTER_MAP = FactoryDict(_get_panel_bg_np_getter)
