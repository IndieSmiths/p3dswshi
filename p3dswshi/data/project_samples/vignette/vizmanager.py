"""Facility with vizualization manager class."""

### third-party imports

# it is safe to import the global base reference on this module,
# since by the time this is executed, ShowBase is already instantiated
from direct.showbase.ShowBaseGlobal import base

from panda3d.core import CardMaker



### as can be seen in the imports above, for this visualization solution,
### in addition to the showbase instance, all I needed was the card maker
### class, but feel free to import whatever you need

### if your visualization requires that you reference additional files in the
### project folder, you can reference them using the stardard library class
### pathlib.Path (plus panda3d.core.Filename, if required). For instance, if
### there was a .gltf model in this folder, this is how I'd reference it:
###
###     from pathlib import Path
###     from panda3d.core import Filename
###
###     THIS_FOLDER = Path(__file__).parent
###     path_to_my_model = Filename(THIS_FOLDER / 'model.gltf')
###
### Of course, you can use any folder structure you'd like, perhaps saving
### the model and other assets on their own dedicated folder.
###
### This is just to show you how to reference the project folder (the location
### of this module we call THIS_FOLDER) in a platform-independent way, so you
### can then reference other assets as needed.


### class definition

class VizManager:
    """Sets and manages shader visualization.

    This visualization class must be named VizManager (since we know the
    name in advance, we can reference it right away when we load this module
    programmatically.)

    It must have at least the methods described in the next few subsections,
    plus your own custom methods as you see fit.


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
    the state where the user can control the visualization.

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

    It all depends on each case.
    """

    def set_up(self):
        """Load/create geometry/model for the visualization.

        Also perform other setups if needed.

        We don't set the shader itself on the nodepath here, though.
        The reason for that is that this is done in the set_shader()
        method of this class.

        This method is executed once after instantiation of the class, but it
        will also be executed again when reloading the visualization (in which
        case the tear_down() method will be executed before it)
        """

        ### here I create the geometry needed for visualizing the shader
        ###
        ### you are free to do whatever you want, load models, etc.; for this
        ### vignette shader (made by totex user on GitHub), as simple plane
        ### suffices
        
        _cm = CardMaker('plane')
        _cm.setFrameFullscreenQuad()

        plane_np = self.plane_np = base.render2d.attachNewNode(_cm.generate())
        plane_np.setX(1)

        self.reset_resolution_uniform()

        ### adding event listeners is okay; just make sure the actions performed
        ### don't conflict with actions performed on the app in response to the
        ### same events (just experiment)
        base.accept('aspectRatioChanged', self.reset_resolution_uniform)

    def set_shader(self, shader):
        """(Re)set shader.

        Called when this is instantiated, then again every time the shader
        is changed via widgets.
        """
        self.plane_np.set_shader(shader)

    ### since the visualization is a single plane, there's no need for extra
    ### controls or setups for the visualization when entering/leaving
    ### visualization navigation mode, so we leave the methods empty, but you
    ### could use them to set up stuff to be available when within the
    ### visualization context

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    ### cleanup method to undo what you did within set_up()

    def tear_down(self):

        base.ignore('aspectRatioChanged')

        self.plane_np.removeNode()
        del self.plane_np

    ### you can add other methods as needed

    def reset_resolution_uniform(self):

        self.plane_np.set_shader_input(

            'resolution',

            (
                base.win.getXSize(),
                base.win.getYSize(),
            ),

        )
