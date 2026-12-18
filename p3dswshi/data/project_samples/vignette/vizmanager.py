"""Facility with vizualization manager class."""

### third-party imports

# it is safe to import the global base reference on this module,
# since by the time this is executed, ShowBase is already instantiated
from direct.showbase.ShowBaseGlobal import base

from direct.showbase.DirectObject import DirectObject

from panda3d.core import CardMaker



### as can be seen in the imports above, for this visualization solution,
### in addition to the showbase instance and DirectObject class, all I needed
### was the card maker class, but feel free to import whatever you need
###
### the DirectObject import is actually only needed if you plan to subclass it
### in order to listen to events; you could even use base.accept/ignore to
### listen to events if you wish, but that would risk conflicts with the app,
### since the app use those methods to listen to/ignore events;


### if your visualization requires that you reference additional files in the
### project folder, you can reference them using the stardard library class
### pathlib.Path combined with panda3d.core.Filename. For instance, if
### there was a .gltf model in this folder, this is how I'd reference it:
###
###     from pathlib import Path
###     from panda3d.core import Filename
###
###     THIS_FOLDER = Path(__file__).parent
###
###     path_to_my_model = (
###         Filename.from_os_specific(str(THIS_FOLDER / 'model.gltf'))
###     )
###
### Of course, you can use any folder structure you'd like, perhaps saving
### the model and other assets on their own dedicated folder. Just make sure
### you pass the string version of the path to Filename.from_os_specific(),
### even if you end up having to stringify the Filename again (str(Filename));
### this is important because Filename.from_os_specific() makes sure paths
### used with Panda3D API conform to the Panda3D filename syntax as explained
### on the link below:
###
### https://docs.panda3d.org/1.10
### /python/programming/advanced-loading/filename-syntax
###
### This is just to show you how to reference the project folder (the location
### of this module we call THIS_FOLDER) in a platform-independent way and use
### it in accordance with Panda3D filename syntax, so you can reference other
### assets as needed.
###
### Technically you don't even need pathlib.Path for that, but it is very
### useful to manipulate paths in platform-independent ways and Filename
### only has a subset of its capabilities (with the exception of a few
### extra methods like from_os_specific(), of course)


### you don't need to put all your code within the class; if there's stuff
### you can reuse without the need for extra setup/tearing down, then you
### can put them at the top level of the module, like this card maker which
### I intend to reuse for generating the geometry needed for my visuals
### (a simple plane)

_CM = CardMaker('plane')
_CM.setFrameFullscreenQuad()



### class definition

class VizManager(DirectObject):
    """Sets and manages shader visualization.

    This visualization class must be named VizManager (since we know the
    name in advance, we can reference it right away when we load this module
    programmatically.)

    Being a subclass of direct.showbase.DirectObject.DirectObject is actually
    optional. You only need to do it if your visualization needs to listen to
    events.

    This class must have at least the methods described in the next few
    subsections, plus your own custom methods to aid in your visualization
    as you see fit.


    set_up() and tear_down() methods
    ================================

    The set_up() method, of course, where you create/load visuals with
    which to visualize your shader and perform other needed setups.

    The tear_down() is its counterpart, which is responsible for cleanup.

    set_up() is executed once after instantiating this viz manager class
    and after that it is only executed again when reloading the vizualization,
    but only after calling its tear_down() counterpart.


    set_shader()
    ============

    A set_shader() method, where the shader is received and set on the
    visual (nodepath) you loaded/created in order to visualize the shader.

    It is called when this viz manager is instantiated, after the set_up()
    method, but also called again every time the shader is edited via
    widgets in the app.


    on_enter() and on_exit() methods
    ================================

    on_enter() and on_exit() methods to execute setups when entering/exitting
    the context where the user can control the visualization.

    These are used for you to enable/disable controls to help you better
    visualize the shader (stuff like rotating or moving the camera(s),
    geometry, model, etc).

    Enabling/disabling the default mouse-camera routine should be enough for
    many cases (base.enableMouse/base.disableMouse). To enable mouse-camera
    routine, though, beware the needed additional steps, mentioned in the
    manual:

        https://docs.panda3d.org/1.10/python/programming/hardware-support
        /mouse-support#re-enabling-mouse-control

        "If you need to re-enable the mouse control of the camera, you have
        to adjust mouseInterfaceNode to the current camera transformation:"

        code:

            mat = Mat4(camera.getMat())
            mat.invertInPlace()
            base.mouseInterfaceNode.setMat(mat)
            base.enableMouse()

    For shaders that are displayed on a single plane you might even leave
    the on_enter()/on_exit() methods empty, since there should be no need
    for any extra controls to visualize your shader (that is, you don't
    need to rotate the view).

    As usual, it all depends on each case.
    """

    def set_up(self):
        """Load/create geometry/model for the visualization.

        Also perform other setups if needed.

        We don't set the shader itself on the nodepath here, though.
        The reason for that is that this is done in the set_shader()
        method of this class.

        This method is executed once after instantiation of the class, but it
        will also be executed again when reloading the visualization (in which
        case the tear_down() method will be executed before it).
        """

        ### creating and placing the visual

        ## here I create the geometry needed for visualizing the shader
        ##
        ## you are free to do whatever you want, load models, etc.; for this
        ## vignette shader (made by totex user on GitHub), as simple plane
        ## suffices
        plane_np = self.plane_np = base.render2d.attachNewNode(_CM.generate())

        ## I can place my visual anywhere, since the shader code is overlayed
        ## on top of the visualization, but even so I prefer to keep the
        ## visuals a bit to the right of the screen
        plane_np.setX(1)


        ### other setups

        ## executing a routine to set a uniform for my shader; remember:
        ## whatever you do here depends on your specific needs for your
        ## shader/visualization
        self.reset_resolution_uniform()

        ## another need of my shader is to respond to changes in screen
        ## resolution, so I listen to the appropriate event in order to
        ## reset the respective uniform
        self.accept('aspectRatioChanged', self.reset_resolution_uniform)

    def set_shader(self, shader):
        """(Re)set shader.

        Called when this is instantiated, then again every time the shader
        is changed via widgets.
        """
        self.plane_np.set_shader(shader)

    ### since the visualization is a single plane, there's no need for extra
    ### controls or setups for the visualization when entering/leaving
    ### visualization context, so we leave the methods empty, but you
    ### could use them to switch on/off stuff that must be available only
    ### within the visualization context, like listening to events that
    ### are of interest only within that context;
    ###
    ### by stopping listening to such events when leaving the visualization
    ### context (when executing on_exit()), you prevent the visualization
    ### from listening to events triggered with the intent of being listened
    ### in other contexts (for instance, in response to your actions when
    ### interacting with widgets to edit the shaders in their respective
    ### contexts (vertex or fragment)

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    ### cleanup method to undo what you did within set_up()

    def tear_down(self):

        ### stop listening to any event at all
        self.ignoreAll()

        ### clean up the node/nodepath and attribute

        self.plane_np.removeNode()
        del self.plane_np

    ### you can add other methods as needed; here's a routine to that listens
    ### to 'aspectRatioChanged' events in order to reset the resolution
    ### uniform

    def reset_resolution_uniform(self):

        self.plane_np.set_shader_input(

            'resolution',

            (
                base.win.getXSize(),
                base.win.getYSize(),
            ),

        )

