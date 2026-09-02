"""Facility for gathering and setting up app-wide states.

That is, states that determine the overall behaviour of the app.

For the purposes of creating each state: what do we consider a state?
That is, how do we know whether we need to create another state?

The answer is: how it reacts to input from user and possibly from other
elements of the app.

In other words, if it behaves differently, it is a different state.

More precisely, all states must have 04 methods:

"enter" and "exit" methods to perform setups when entering/leaving the
state.

A "handle_input" method to deal with events and keyboard/mouse state
(pressed keys, pressed buttons, mouse position, etc.).

An "update" method to react to other parts of the system other than
inputs.

Any of those may be empty (that is, do nothing), but all must exist so
they can be called in the application loop.
"""

### local imports

from ..ourstdlibs.statemgmt import StateManager

from . import interfacenavigation, viznavigation



app_state_mgr = (

    StateManager(

        state_map = {
            'interface_navigation': interfacenavigation.InterfaceNavigation(),
            'visualization_navigation': viznavigation.VisualizationNavigation(),
        },

        initial_state_name = 'interface_navigation',

    )

)
