

### third-party imports

# it is safe to import the global base reference on this module,
# since by the time this is executed, ShowBase is already instantiated
from direct.showbase.ShowBaseGlobal import base

from panda3d.core import CardMaker, Shader



### class definition

class VizManager:
    """Sets and manages shader visualization.

    This visualization class must be named VizManager (since we know the
    name in advance, we can reference it right away when we load this module
    programmatically.)

    It must have at least the methods described in the next few subsections,
    plus your own custom methods as you see fit.


    __init__() method
    =================

    The __init__() method, of course, where you create/load visuals with
    which to visualize your shader and perform other needed setups;


    set_shader()
    ============

    A set_shader() method, where the shader is created and set on the
    visual (nodepath) you loaded/created in order to visualize the shader.


    enter() and exit() methods
    ==========================

    enter() and exit() methods to execute setups when entering/exitting
    the state where the user can control the visualization.

    These are used for you to enable/disable controls to help you better
    visualize the shader (stuff like rotating or moving the camera(s),
    geometry, model, etc).

    Enabling/disabling the default mouse-camera routine should be enough for
    many cases (base.enableMouse/base.disableMouse).

    For shaders that are displayed on a single plane you might even leave
    those methods empty, since there should be no need for any extra controls
    to visualize your shader.

    It all depends on each case.
    """

    def __init__(self):
        """Load/create geometry/model for the visualization.

        Also perform other setups if needed.

        We don't set the shader itself on the nodepath here, though.
        The reason for that is that this is done in the set_shader()
        method of this class.
        """

        ### here I create the geometry needed for visualizing the shader
        ###
        ### you are free to do whatever you want, load models, etc.; for this
        ### vignette shader (made by totex user on GitHub), as simple plane
        ### suffices
        
        _cm = CardMaker('plane')

        plane = self.plane = base.render.attachNewNode(_cm.generate())

        #plane.setColor(0., 0., 0., 1.)
        base.camera.setPos(-.2, -3, .5)

        self.reset_resolution_uniform()

        ### adding event listeners is okay; just make sure the actions performed
        ### don't conflict with actions performed on the app in response to the
        ### same events (just experiment)
        base.accept("aspectRatioChanged", self.reset_resolution_uniform)

    def set_shader(self, vert_text, frag_text):
        """(Re)set shader.

        Called when this is instantiated, then again every time the shader
        is changed via widgets.
        """

        self.plane.set_shader(

            Shader.make(
                Shader.SL_GLSL,
                vertex=vert_text,
                fragment=frag_text,
            )

        )

    ### since the visualization is a single plane, there's no need for extra
    ### controls or setups for the visualization when entering/leaving
    ### visualization navigation mode, so we leave the methods empty

    def enter(self):
        pass

    def exit(self):
        pass


    ### you can add other methods as needed

    def reset_resolution_uniform(self):

        self.plane.set_shader_input(

            'resolution',

            (
                base.win.getXSize(),
                base.win.getYSize(),
            ),

        )
