
### standard library imports

from colorsys import hls_to_rgb

from itertools import count


### third-party imports
from panda3d.core import PNMImage, LVecBase4f


### local imports

from ...p3dsetup import SYNTAX_COLORS_MANAGER

from ...pixel2dutils.nodepathmaker import NODEPATH_MAKER_MAP

from ...pnmdraw import draw_border



def _get_hue_slider_pnm_image():

    ### make actual slider

    width = 362
    height = 25

    img = PNMImage(width, height)

    set_xel = img.setXel

    lightness = 0.5
    saturation = 1.0

    for x in range(1, width):

        hue_degree = x-1
        hue = hue_degree / 360

        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    left_padding = right_padding = 20
    bottom_padding = top_padding = 0

    img.expandBorder(
        left_padding,
        right_padding,
        bottom_padding,
        top_padding,
        LVecBase4f(*SYNTAX_COLORS_MANAGER.bg_color, 1.)
    )

    ###
    return img

hue_slider_maker = NODEPATH_MAKER_MAP[_get_hue_slider_pnm_image()]


def _get_lightness_slider_pnm_image():

    ### make actual slider

    width = 362
    height = 25

    img = PNMImage(width, height)

    set_xel = img.setXel

    hue = 0.0
    saturation = 0.0

    for x in range(1, width):

        lightness = (x-1) / 360
        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    left_padding = right_padding = 20
    bottom_padding = top_padding = 0

    img.expandBorder(
        left_padding,
        right_padding,
        bottom_padding,
        top_padding,
        LVecBase4f(*SYNTAX_COLORS_MANAGER.bg_color, 1.)
    )

    ###

    return img

lightness_slider_maker = NODEPATH_MAKER_MAP[_get_lightness_slider_pnm_image()]


def _get_saturation_slider_pnm_image():

    ### make actual slider

    width = 362
    height = 25

    img = PNMImage(width, height)

    set_xel = img.setXel

    hue = 0.0

    for x in range(1, width):

        saturation = (x-1) / 360
        lightness = 1 - (saturation / 2)

        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    ###
    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    left_padding = right_padding = 20
    bottom_padding = top_padding = 0

    img.expandBorder(
        left_padding,
        right_padding,
        bottom_padding,
        top_padding,
        LVecBase4f(*SYNTAX_COLORS_MANAGER.bg_color, 1.)
    )

    ###
    return img

saturation_slider_maker = NODEPATH_MAKER_MAP[_get_saturation_slider_pnm_image()]

