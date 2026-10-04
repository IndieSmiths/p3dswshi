"""Facility with 3D level editor."""

### standard library import
from functools import partial


### third-party import
from direct.task import Task


### local imports

from .p3dsetup import base

from .config import REFS

from .shadercontrolsstate import ShaderControlsState
from .viznavigationstate import VisualizationNavigationState
from .uianimator import UIAnimator



def run():

    ### instantiate and store states

    REFS.states.shader_controls = ShaderControlsState()
    REFS.states.viz_navigation = VisualizationNavigationState()
    REFS.states.ui_animator = UIAnimator()

    ### assign the current state and enter it

    REFS.state = REFS.states.shader_controls
    REFS.state.enter()

    ### app loop task

    def advance_loop(_):

        current_state = REFS.state
        current_state.update()

        if REFS.state is not current_state:

            current_state.exit()
            REFS.state.enter()

        return Task.cont

    base.taskMgr.add(advance_loop)

    ### regardless of state, quit on escape (at least for now)
    base.accept('escape', base.userExit)

    ### run
    base.run()

