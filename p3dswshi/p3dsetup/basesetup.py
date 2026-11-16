"""Facility for setup functions."""

### standard library imports
from operator import mul, truediv


### third-party import
from panda3d.core import WindowProperties, ModifierButtons



def _setup_base_and_get_window_size(base, aspect_ratio):
    """Perform setups on given ShowBase instance, return window size used."""

    ### get object containing display info

    base.makeDefaultPipe()
    di = base.pipe.getDisplayInformation()

    ### instantiate object used to setup window properties
    winProps = WindowProperties()

    ### get all sizes supported by display

    sizes = {
        
        (
            di.getDisplayModeWidth(index),
            di.getDisplayModeHeight(index),
        )

        for index in range(di.getTotalDisplayModes())

    }

    ### some OS'es might not report any resolutions, so we check they
    ### exist;
    ###
    ### if it is the case we filter them further to fit our desired
    ### aspect ratio, picking the one with the largest area

    if len(sizes):

        ### filter out sizes that don't fit our desired aspect ratio

        filtered_sizes = list(
            filter(
                (lambda size: truediv(*size) == aspect_ratio),
                sizes,
            )
        )

        ### sort with largest area first and pick it

        filtered_sizes.sort(
            key=(lambda size: mul(*size)),
            reverse=True,
        )

        size_to_use = filtered_sizes[0]

    ### if resolutions are not reported, we pick what we assume to be
    ### a safe bet, a resolution that most displays are capable of nowadays

    else:
        size_to_use = (1280, 720)

    ### set size chosen size
    winProps.setSize(*size_to_use)

    ### set title
    winProps.setTitle("p3dswshi")

    ### disable camera controls through mouse
    base.disableMouse()

    ### open window with properties we set
    base.openDefaultWindow(props = winProps)

    ### turn off modifier compound events (for instance, rather than "shift-a",
    ### sends separate "shift" and "a" events; code from Panda3D manual:
    ###
    ### https://docs.panda3d.org/1.10/python
    ### /programming/hardware-support/keyboard-support#modifier-keys

    base.mouseWatcherNode.set_modifier_buttons(ModifierButtons())
    base.buttonThrowers[0].node().set_modifier_buttons(ModifierButtons())

    ### finally return the size used
    return size_to_use
