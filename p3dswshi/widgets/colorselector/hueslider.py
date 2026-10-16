
### third-party import
from panda3d.core import PNMImage


### local import
from ...pixel2dutils.nodepathmaker import NODEPATH_MAKER_MAP


def _get_hue_slider_pnm_image():

    width = 359
    height = 25

    img = PNMImage(width, height)
    img.fill(0.0, 0.0, 1.0)

    return img

    #for x in range(width):
        #for y in range(height):


hue_slider_maker = NODEPATH_MAKER_MAP[_get_hue_slider_pnm_image()]
