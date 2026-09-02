"""Facility with state where users navigate the visualization."""

### local imports
from ...p3dsetup.constants import base, is_key_pressed



class VisualizationNavigation:
    """State where users navigate the visualization to inspect it."""

    def __init__(self):
        ...

    def enter(self):
        ...

    def exit(self):
        ...

    def update(self):
        ...
