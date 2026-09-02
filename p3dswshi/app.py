"""Facility with 3D level editor."""

### standard library import
from functools import partial


### third-party import
from direct.task import Task


### local imports

from .p3dsetup.constants import base

from .appstates import app_state_mgr





def run():

    ### app loop task

    def advance_loop(_):

        state = app_state_mgr.state

        if (new_state_name := state.update()):
            app_state_mgr.switch_state(new_state_name)

        return Task.cont

    base.taskMgr.add(advance_loop)

    ### quit on escape
    base.accept('escape', base.userExit)

    ### run
    base.run()


