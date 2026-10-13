"""Facility with code to create textured cards for use in pixel2d.

Original code was created by panda3d forum user "zhao", then adapted by user "ken".

It can be found on this forum thread:

https://discourse.panda3d.org/t/a-non-power-of-2-pixel-centric-texture-loader-for-directgui/7442

The code was then refactored/adapted again for usage here.
"""

### standard library imports
from math import log, ceil


### third-party imports

from panda3d.core import (
    CardMaker,
    NodePath,
    PNMImage,
    Texture,
    Point2,
    TextureStage,
    TransparencyAttrib,
)



### module level objects

def _get_next_power_of_2(n):
    return 2**int(ceil(log(n, 2)))

_card_maker = CardMaker('CardMaker')


### functions

def get_pixel2d_card_from_pnmimage(pnm_image):
    """Return nodepath w/ geometry from a card maker textured w/ a PNMImage.

    The geometry is properly scaled/textured for usage in the pixel2d branch.
    """

    old_width = pnm_image.getXSize()
    old_height = pnm_image.getYSize()

    newWidth = _get_next_power_of_2(old_width)
    newHeight = _get_next_power_of_2(old_height)

    ###

    new_pnm_image = PNMImage(newWidth, newHeight)

    if pnm_image.hasAlpha():
        new_pnm_image.addAlpha()

    new_pnm_image.copySubImage(pnm_image, 0, 0, 0, 0)

    tex = Texture()
    tex.load(new_pnm_image)

    ###

    _card_maker.setFrame(0, old_width, 0, old_height)

    fU = float(old_width)/newWidth
    fV = float(old_height)/newHeight

    # _card_maker.setHasUvs(True)
    _card_maker.setUvRange(Point2(0, 0), Point2(fU, fV))

    card_np = NodePath(_card_maker.generate())
    card_np.setTexture(tex)
    card_np.setTexOffset(TextureStage.getDefault(), 0, 1-fV)

    if pnm_image.hasAlpha():
        card_np.setTransparency(TransparencyAttrib.MAlpha)

    return card_np


def get_pixel2d_card_from_filename(filename):
    """Return nodepath w/ geometry from a card maker textured w/ given file.

    The geometry is properly scaled/textured for usage in the pixel2d branch.
    """
    pnm_image = PNMImage()
    assert pnm_image.read(filename)

    return get_pixel_2d_card_from_pnmimage(pnm_image)

