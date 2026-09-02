"""Facility for state management class."""


class StateManager:
    """Manages state switching and setup.

    Meant to be employed for managing any kind and level/complexity
    of interaction inside the app, from app-wide state management to
    managing the state of other subelements or subareas of the app.
    """

    def __init__(self, state_map, initial_state_name):
        """Store and setup states.

        Parameters
        ==========
        state_map (dict)
            maps strings to the state objects they represent.
        initial_state_name (string)
            name of initial state; used to retrieve such state from the
            given map and setting it up.
        """

        ### store map and reference this manager in its values
        ### (the state objects)

        self.state_map = state_map

        for state in state_map.values():
            state.mgr = self

        ### reference the current (initial) state and execute
        ### its "enter" routine

        self.state = state_map[initial_state_name]
        self.state.enter()

    def switch_state(self, state_name):
        """Switch state to given one."""

        ### exit current state
        self.state.exit()

        ### replace by new current state
        self.state = self.state_map[state_name]

        ### execute "enter" routine for new current state
        self.state.enter()
