"""Facility with code to create nodepaths for (re)use in pixel2d.

Original code was created by panda3d forum user "zhao", then adapted by user "ken".

It can be found on this forum thread:

https://discourse.panda3d.org/t/a-non-power-of-2-pixel-centric-texture-loader-for-directgui/7442

The code was then refactored/adapted again for usage in this app.
"""

### standard library imports
from math import log, ceil


### third-party imports

from panda3d.core import (
    CardMaker,
    GeomNode,
    NodePath,
    PNMImage,
    Texture,
    Point2,
    TextureStage,
    TransparencyAttrib,
    Filename,
)



### utility function

def _get_next_power_of_2(n):
    return 2**int(ceil(log(n, 2)))


class NodePath2DVisualsManager:
    """Manages data and operations needed to reuse visuals in nodepaths.

    More specifically, in nodepaths with 2D visuals meant for use under the
    pixel2d branch.

    The instances of this class are used to create geometry for a new nodepath,
    attach it to a given parent and set up the resulting nodepath further.
    
    Each instance is meant to create the geom for a specific visual based on
    a filename (which is loaded as a PNMImage instance) or an existing PNMImage
    instance, promoting reuse of such visual and preventing needless
    recalculations.

    By default we only keep a reference to the texture created so we can
    reuse it, but if requested we can also keep references to the PNMImage
    instances in order to update them and then the texture if needed.


    Note on unwanted "seams" on texture
    ===================================

    Due to the change in UV range in the texture (because we only use a portion
    of the texture area), unwanted "seams" appear at the edges of the visual in
    some cases. Or, at least, that's what seems to be the cause.

    The current measure of using...

        texture.setMinfilter(Texture.FT_nearest)
        texture.setMagfilter(Texture.FT_nearest)

    ...plus slightly offsetting the value of the third argument by multiplying
    it by .999 (the original solution only used "1-self.fV", without the
    multiplication)

    ...seems to solve the problem for most instances of this class used until
    now (at the moment of writing, only the progressbar-like background of
    int float entry widgets actually has a slight darker border showing at
    their bottom and left sides, barely perceptible, which is something to
    investigate in the future).

    However, other measures were attempted before and although they did not
    solve all instances where visuals had unwanted seams, they did succeed in
    some of them, thus, I thought it was important to document such measures
    here in case new related problems arise or simply because they may still
    be useful in other specific similar cases.

    I'll present such measures in the following paragraphs, but before that
    I'd like to note that once I understand all of this problem better, in
    case there isn't a single solution, I intend to allow the specific
    solution (or combination of solutions) used to be requested via
    a dedicated parameter in the __init__ method.

    One of such measures was setting the texture wrap mode like this:

        texture.setWrapU(Texture.WM_clamp)
        texture.setWrapV(Texture.WM_clamp)

    Another one (which was actually used in conjunction with the previous one),
    was to slightly shift the texture offset on the nodepath itself, which was
    done in a later step in this pipeline, more specifically within the
    _set_np() method, it was like this (the accompanying comment used then was
    also included here for further context):

        np.setTexOffset(

            TextureStage.getDefault(),

            # in the original solution, this value was 0 rather than
            # minus-half-a-pixel but, in addition to setting the WM_clamp
            # wrap mode for the texture after creating it, this measure
            # helps preventing what seems to be a texture wrapping problem
            # or UV setting problem (most likely on our end);
            -self.half_a_pixel_for_U,


            1-self.fV,

        )

    This "half-a-pixel" was calculated like this in a previous step:

    for U: self.half_a_pixel_for_U = .5 / scaled_width

    For V we would do something similar:

    self.half_a_pixel_for_V = .5 / scaled_height

    But although we tried, we didn't find useful shifting the V value on the
    call above (for the "1-self.fV" argument), so we never actually calculated
    or used that value.
    """

    def __init__(self, visuals_source, keep_images=False):
        """Perform setups to promote reuse of visuals from given image.

        Parameters
        ==========

        visuals_source (panda3d.core.PNMImage or panda3d.core.Filename)

            It is either a PNMImage instance with the visuals to be used
            or a Filename pointing to a image file from which to retrieve
            visuals for a new PNMImage to be created.

        keep_images (bool)

            whether to store the original images (the visuals received
            via this method and the scaled version with power-of-2
            dimensions created from it) that are used to create/set the
            texture (the texture is kept regardless, as it is reused
            whenever a new node is generated); if set to True, the images
            are kept and it means you can later update the original one
            and have the scaled version and the texture updated automatically
            for you using the update_texture_visuals() method.
        """

        self.keep_images = keep_images

        if isinstance(visuals_source, Filename):

            self._set_data_for_visuals_from_image_file(
                p3d_filename=visuals_source
            )

        elif isinstance(visuals_source, PNMImage):
            self._set_data_for_visual_from_pnm_image(pnm_image=visuals_source)

        else:

            _type = type(visual_source)

            raise TypeError(
                "Type of 'p3d_pnm_image_or_p3d_filename' must be"
                " panda3d.core.PNMImage or panda3d.core.Filename,"
                f" not {_type}"
            )

    def _set_data_for_visuals_from_image_file(self, p3d_filename):
        """Create/calculate objects/values for reuse of image from path."""

        pnm_image = PNMImage()

        if pnm_image.read(p3d_filename):
            self._set_data_for_visual_from_pnm_image(pnm_image)

        else:

            raise ValueError(
                "Couldn't read image from given panda3d.core.Filename"
                f" {p3d_filename!r}"
            )

    def _set_data_for_visual_from_pnm_image(self, pnm_image):
        """Create/calculate objects/values for reuse of given pnm image."""

        ### get/calculate dimensions

        width = pnm_image.getXSize()
        height = pnm_image.getYSize()

        scaled_width = _get_next_power_of_2(width)
        scaled_height = _get_next_power_of_2(height)

        ###

        scaled_pnm_image = PNMImage(scaled_width, scaled_height)

        if (has_alpha := pnm_image.hasAlpha()):
            scaled_pnm_image.addAlpha()

        scaled_pnm_image.copySubImage(pnm_image, 0, 0, 0, 0)

        ### create texture and load visuals from new pnm image

        texture = Texture()
        texture.load(scaled_pnm_image)

        ## set the texture filter types to "nearest" for both
        ## minification and magnification

        texture.setMinfilter(Texture.FT_nearest)
        texture.setMagfilter(Texture.FT_nearest)

        ### create and set card maker, calculating needed values

        card_maker = CardMaker('temp card')

        card_maker.setFrame(0, width, 0, height)

        fU = width / scaled_width
        fV = height / scaled_height

        # no need for card_maker.setHasUvs(True) in advance, as it is the
        # default setting
        card_maker.setUvRange(Point2(0, 0), Point2(fU, fV))


        ### store objects/values for reuse

        ## store geom for reuse

        geom_node = card_maker.generate()

        # XXX using getGeom() wouldn't work here, because a "const" reference
        # would be returned, and GeomNode.addGeom() (which we use when
        # instantiating a new geom node) doesn't accept it;
        #
        # schedule some time to confirm on the forum whether this is really
        # the best approach to reusing a geom; I think it is, but it is best
        # to confirm with more experienced users
        self.geom = geom_node.modifyGeom(0)

        # we won't need the original geom anymore (doing this seems to cause
        # no issues)
        geom_node.removeAllGeoms()


        ## other objects/values

        self.has_alpha = has_alpha
        self.texture = texture
        self.fV = fV

        ## if requested, keep references to the PNMImage instances used,
        ## so we can update them and then the texture later if needed

        if self.keep_images:

            self.pnm_image = pnm_image
            self.scaled_pnm_image = scaled_pnm_image

    def get_new_nodepath(self):
        """Create, set and return new nodepath w/ visuals."""

        np = NodePath(self._get_geom_node())
        self._set_np(np)

        return np

    def attach_new_node_to_parent(self, parent):
        """Create parented node, set and return nodepath w/ visuals."""

        np = parent.attachNewNode(self._get_geom_node())
        self._set_np(np)

        return np

    def _get_geom_node(self):

        geom_node = GeomNode(self.__class__.__name__ + '.geom_node')
        geom_node.addGeom(self.geom)

        return geom_node


    def _set_np(self, np):
        """Perform setups so visual are shown properly in np."""

        np.setTexture(self.texture)
        np.setTexOffset(TextureStage.getDefault(), 0, (1-self.fV)*.999)

        if self.has_alpha:
            np.setTransparency(TransparencyAttrib.MAlpha)

    def update_texture_visuals(self):
        """Update texture visuals with pnm image data.

        We do so by updating the scaled pnm image with the contents from the
        original one, then updating the texture with teh scaled pnm image.
        """

        if not self.keep_images:
            return

        self.scaled_pnm_image.copySubImage(self.pnm_image, 0, 0, 0, 0)
        self.texture.load(self.scaled_pnm_image)

