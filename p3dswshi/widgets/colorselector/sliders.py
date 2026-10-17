
### standard library imports

from colorsys import hls_to_rgb

from itertools import count


### third-party import
from panda3d.core import PNMImage


### local imports

from ...p3dsetup import SYNTAX_COLORS_MANAGER
from ...pixel2dutils.nodepathmaker import NODEPATH_MAKER_MAP



def _get_hue_slider_pnm_image():

    hue_range = 360
    left_padding = right_padding = 20

    width = left_padding + hue_range + right_padding

    height = 25

    img = PNMImage(width, height)

    ### fill with theme's fg color
    img.fill(*SYNTAX_COLORS_MANAGER.bg_color)

    ### then draw the hue range in the middle

    set_xel = img.setXel

    lightness = 0.5
    saturation = 1.0

    for x, hue_degree in zip(count(left_padding), range(361)):

        hue = hue_degree / 360
        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    ###
    return img


hue_slider_maker = NODEPATH_MAKER_MAP[_get_hue_slider_pnm_image()]


def _get_lightness_slider_pnm_image():

    lightness_range = 360
    left_padding = right_padding = 20

    width = left_padding + lightness_range + right_padding

    height = 25

    img = PNMImage(width, height)

    ### fill with theme's fg color
    img.fill(*SYNTAX_COLORS_MANAGER.bg_color)

    ### then draw the hue range in the middle

    set_xel = img.setXel

    hue = 0.0
    saturation = 0.0

    for x, lightness_value in zip(count(left_padding), range(361)):

        lightness = lightness_value / 360
        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    ###
    return img


lightness_slider_maker = NODEPATH_MAKER_MAP[_get_lightness_slider_pnm_image()]

def _get_saturation_slider_pnm_image():

    saturation_range = 360
    left_padding = right_padding = 20

    width = left_padding + saturation_range + right_padding

    height = 25

    img = PNMImage(width, height)

    ### fill with theme's fg color
    img.fill(*SYNTAX_COLORS_MANAGER.bg_color)

    ### then draw the hue range in the middle

    set_xel = img.setXel

    hue = 0.0

    for x, saturation_value in zip(count(left_padding), range(361)):

        saturation = saturation_value / 360
        lightness = 1 - (saturation / 2)

        r, g, b = hls_to_rgb(hue, lightness, saturation)

        for y in range(height):

            set_xel(x, y, r, g, b)

    ###
    return img

saturation_slider_maker = NODEPATH_MAKER_MAP[_get_saturation_slider_pnm_image()]
