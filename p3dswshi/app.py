"""Facility with 3D level editor."""

### standard library import
from runpy import run_path


### local imports

from .p3dsetup import base

from .config import REFS

from .shadercontrolsstate import ShaderControlsState
from .viznavigationstate import VisualizationNavigationState
from .intervalstate import IntervalState
from .typingstate import TypingState
from .filebrowser import FileBrowser
from .dialog import DialogManager

from .sharedresources import toolbar, contextbar



def run():

    toolbar.pm.topleft = (10, -10)

    contextbar.pm.topleft = (
        toolbar.pm.left,
        toolbar.pm.bottom - 10,
    )

    ### instantiate and reference the viz manager

    REFS.viz_manager = (
        run_path(REFS.project_path / 'vizmanager.py')['VizManager']()
    )

    ### instantiate and store states

    REFS.states.shader_controls = ShaderControlsState()
    REFS.states.viz_navigation = VisualizationNavigationState()
    REFS.states.interval = IntervalState()
    REFS.states.typing = TypingState()
    REFS.states.file_browser = FileBrowser()
    REFS.states.dialog_manager = DialogManager()

    ### assign the current state and enter it

    REFS.state = REFS.states.shader_controls
    REFS.state.enter()

    ### app loop task

    def advance_loop(task):

        if REFS.next_state is not None:

            REFS.state.exit()
            REFS.state = REFS.next_state
            REFS.next_state = None
            REFS.state.enter()

        REFS.state.update()

        return task.cont

    base.taskMgr.add(advance_loop)

    ### run
    base.run()

