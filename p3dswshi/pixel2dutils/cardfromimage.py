"""Facility with code to create nodepaths for (re)use in pixel2d.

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


### local import
from ..factorydict import FactoryDict



### utility function

def _get_next_power_of_2(n):
    return 2**int(ceil(log(n, 2)))


### class that uses the builder pattern (instances of this class exist solely
### to create and set up a new instance of another class);
###
### in this case, the instances are used to create geometry for a new nodepath,
### attach it to a given parent and set up the resulting nodepath further;
###
### each instance is meant to create the geom for a specific visual based on
### a filename (which is loaded as a PNMImage instance) or an existing PNMImage
### instance, promoting reuse of such visual and preventing needless
### recalculations;
###
### rather than instantiated directly, it is meant to be used as an factory
### for a collections.defaultdict-like custom dict instance right below the
### class definition

class _ReusableNodePathMaker:

    def __init__(self, path_str_or_pnm_image):
        """Perform setups to promote reuse of visuals from given image."""

        self.path_str_or_pnm_image = path_str_or_pnm_image
        self.set_data_for_visual()

    def set_data_for_visual(self):
        """Trigger calculations, instantiations, etc."""

        visual_source = self.path_str_or_pnm_image

        if isinstance(visual_source, str):
            self.set_data_for_visuals_from_image_file(img_path=visual_source)

        elif isinstance(visual_source, PNMImage):
            self.set_data_for_visual_from_pnm_image(pnm_image=visual_source)

    def set_data_for_visuals_from_image_file(self, img_path):
        """Create/calculate objects/values for reuse of image from path."""

        pnm_image = PNMImage()

        if pnm_image.read(img_path):
            set_data_for_visual_from_pnm_image(pnm_image)

        else:

            raise ValueError(
                f"Couldn't read image from given path {img_path!r}"
            )

    def set_data_for_visual_from_pnm_image(self, pnm_image):
        """Create/calculate objects/values for reuse of given pnm image."""

        old_width = pnm_image.getXSize()
        old_height = pnm_image.getYSize()

        new_width = _get_next_power_of_2(old_width)
        new_height = _get_next_power_of_2(old_height)

        ###

        new_pnm_image = PNMImage(new_width, new_height)

        if (has_alpha := pnm_image.hasAlpha()):
            new_pnm_image.addAlpha()

        new_pnm_image.copySubImage(pnm_image, 0, 0, 0, 0)

        ### create texture and load visuals from new pnm image

        texture = Texture()
        texture.load(new_pnm_image)

        ### create and set card maker, calculating needed values

        # TODO wouldn't storing the Geom from CardMaker.generate() suffice?
        # check it;
        card_maker = CardMaker(self.__class__.__name__ + '.card_maker')

        card_maker.setFrame(0, old_width, 0, old_height)

        fU = float(old_width) / new_width
        fV = float(old_height) / new_height

        # no need for card_maker.setHasUvs(True) in advance, as it is the
        # default setting
        card_maker.setUvRange(Point2(0, 0), Point2(fU, fV))

        ### store objects/values for reuse

        self.has_alpha = has_alpha
        self.texture = self.texture
        self.card_maker = card_maker
        self.fV = fV

    def get_new_nodepath(self):
        """Create, set and return new nodepath with stored visuals."""

        np = NodePath(self.card_maker.generate())
        self.set_np(np)

        return np

    def attach_new_nodepath(self, parent):
        """Create parented np, set and return it with stored visuals."""

        np = parent.attachNewNode(self.card_maker.generate())
        self.set_np(np)

        return np

    def set_np(self, np):
        """Perform setups so visual are shown properly in np."""

        np.setTexture(self.texture)
        np.setTexOffset(TextureStage.getDefault(), 0, 1-self.fV)

        if self.has_alpha:
            np.setTransparency(TransparencyAttrib.MAlpha)


NODEPATH_MAKER_MAP = FactoryDict(_ReusableNodePathMaker)
