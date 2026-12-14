
### standard library imports

from colorsys import hls_to_rgb

from itertools import count


### third-party imports
from panda3d.core import PNMImage, LVecBase4f


### local imports

from ...pixel2dnputils.visualsmgmt import NodePath2DVisualsManager
from ...pixel2dnputils.visualstools import draw_border



VALUE_RANGE = 360
HEIGHT = 32
LEFT_PADDING = 80
RIGHT_PADDING = 80
BORDER_WIDTH = 1


def _get_hue_slider_pnm_image():

    ### make actual slider

    width = VALUE_RANGE + (BORDER_WIDTH * 2)
    height = 32

    img = PNMImage(width, height)
    img.alphaFill(1.)

    set_xel = img.setXel

    lightness = 0.5
    saturation = 1.0

    start = BORDER_WIDTH

    stop = (
        width
        - BORDER_WIDTH
        + 1 # we add 1 because range()'s "stop" argument is non-inclusive
    )

    for x in range(start, stop):

        hue_degree = x-BORDER_WIDTH
        hue = hue_degree / 360

        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    bottom_padding = top_padding = 0

    img.expandBorder(
        LEFT_PADDING,
        RIGHT_PADDING,
        bottom_padding,
        top_padding,
        LVecBase4f(0.)
    )

    ###
    return img

hue_slider_maker = (
    NodePath2DVisualsManager(_get_hue_slider_pnm_image())
)


def _get_lightness_slider_pnm_image():

    ### make actual slider

    width = VALUE_RANGE + (BORDER_WIDTH * 2)
    height = 32

    img = PNMImage(width, height)
    img.alphaFill(1.)

    set_xel = img.setXel

    hue = 0.0
    saturation = 0.0

    start = BORDER_WIDTH

    stop = (
        width
        - BORDER_WIDTH
        + 1 # we add 1 because range()'s "stop" argument is non-inclusive
    )

    for x in range(start, stop):

        lightness = (x-BORDER_WIDTH) / 360
        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    bottom_padding = top_padding = 0

    img.expandBorder(
        LEFT_PADDING,
        RIGHT_PADDING,
        bottom_padding,
        top_padding,
        LVecBase4f(0.)
    )

    ###

    return img

lightness_slider_maker = (
    NodePath2DVisualsManager(_get_lightness_slider_pnm_image())
)


def _get_saturation_slider_pnm_image():

    ### make actual slider

    width = VALUE_RANGE + (BORDER_WIDTH * 2)
    height = 32

    img = PNMImage(width, height)
    img.alphaFill(1.)

    set_xel = img.setXel

    hue = 0.0

    start = BORDER_WIDTH

    stop = (
        width
        - BORDER_WIDTH
        + 1 # we add 1 because range()'s "stop" argument is non-inclusive
    )

    for x in range(start, stop):

        saturation = (x-BORDER_WIDTH) / 360
        lightness = 1 - (saturation / 2)

        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    ###
    draw_border(img, (.0, .0, .0))

    ### expand horizontally for extra padding

    bottom_padding = top_padding = 0

    img.expandBorder(
        LEFT_PADDING,
        RIGHT_PADDING,
        bottom_padding,
        top_padding,
        LVecBase4f(1., 1., 1., 0.)
    )

    ###
    return img

saturation_slider_maker = (
    NodePath2DVisualsManager(_get_saturation_slider_pnm_image())
)

