
### third-party import
from panda3d.core import PNMImage


def _get_hue_slider_pnm_image():

    width = 359
    height = 25

    img = PNMImage(359, 25)

    for x in range(width):
        for y in range(height):



hue_slider_pnm_image = _get_hue_slider_pnm_image()
