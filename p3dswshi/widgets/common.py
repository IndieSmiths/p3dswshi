"""Common objects for widget usage."""

### third-party import
from panda3d.core import PNMImage, PNMBrush, PNMPainter, LVecBase4f


### local import
from ..pixel2dnputils.visualsmgmt import NodePath2DVisualsManager



def _get_up_pointing_pnm_image():

    ### make actual slider

    width = 20
    height = 30

    img = PNMImage(width, height)
    img.alphaFill(0.)

    ### draw arrow

    ## painter and brushes

    painter = PNMPainter(img)

    painter.setPen(

        PNMBrush.makeSpot(
            LVecBase4f(0., 0., 0., 1.),
            1.0,
            False,
            PNMBrush.BE_set,
        )

    )

    painter.setFill(PNMBrush.makeTransparent())

    ## drawing operations

    midtop = (width // 2, 0)
    midbottom = (width // 2, height)

    painter.drawLine(
        *midtop,
        *midbottom,
    )

    midleft = (0, height // 2)
    midright = (width, height // 2)

    painter.drawLine(
        *midleft,
        *midtop,
    )

    painter.drawLine(
        *midright,
        *midtop,
    )

    ###
    return img


arrow_visuals_manager = (
    NodePath2DVisualsManager(_get_up_pointing_pnm_image())
)
