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



def run():

    ### instantiate and store states

    REFS.states.shader_controls = ShaderControlsState()
    REFS.states.viz_navigation = VisualizationNavigationState()

    ### assign the current state and enter it

    REFS.state = REFS.states.shader_controls
    REFS.state.enter()

    ### app loop task

    def advance_loop(_):

        if (next_state_name := REFS.state.update()):

            next_state = getattr(REFS.states, next_state_name)

            REFS.state.exit()
            next_state.enter()
            REFS.state = next_state

        return Task.cont

    base.taskMgr.add(advance_loop)

    ### regardless of state, quit on escape (at least for now)
    base.accept('escape', base.userExit)

    ### run
    base.run()

