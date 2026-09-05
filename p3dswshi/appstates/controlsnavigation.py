"""Facility with state where users navigate controls (text and widgets)."""

### standard library import
from functools import partial


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode


### local imports

from ..p3dsetup.constants import (
    base,
    gui_anchor_np,
    is_key_pressed,
    get_mouse_pos,
)

from ..our3rdlibs.text2d import Text2D
from ..our3rdlibs.pixel2dutils import get_size




text="""
Hello, my friend! We meet again!
It's been a while! Where should we begin?
Feels like forever!

Within my heart are memories
of perfect love that you gave to me.
Oh, I remember!
""".strip()


TEXT_ORIGIN = (40, 0, -10)


class ControlsNavigation:
    """State where users navigate text and widgets to interact with them."""

    def __init__(self):

        self.next_state_name = ''

        self.text2d = Text2D(parent=gui_anchor_np, text=text)

        text_np = self.text2d.np
        text_np.set_pos(TEXT_ORIGIN)

        ###

        y = -30

        button_texts = ("Shader Controls", "Visualization Controls")
        button_key_names = ('shader_controls', 'visualization_controls')

        buttons_map = self.buttons_map = {}

        for index, (button_text, key_name) in (
            enumerate(zip(button_texts, button_key_names))
        ):

            ost = (

                OnscreenText(
                    parent=gui_anchor_np,
                    text=button_text,
                    scale=20,
                    pos=(0, -0),
                    fg=(.1, .1, .1, 1.),
                    bg=(.8, .8, .8, 1.),
                    align=TextNode.ALeft,
                )

            )

            buttons_map[key_name] = ost

            width = get_size(ost.getTightBounds())[0]

            ost.set_pos(10, 0, y)
            ost.set_hpr(0, 0, 90)

            y -= width + 20 # 20 is some padding

        ###

        self.key_name_to_movement_op = {

            key_name: (

                partial(

                    ## operation (sets given component)
                    getattr(text_np, f'set_{component_name}'),

                    ## nodepath being first arguments makes it so the operation
                    ## happens relative to the nodepath
                    text_np,

                    ## delta (amount to increment/decrement) relative to given
                    ## nodepath

                    (

                        # increment/decrement
                        (1 if signal == '+' else -1)

                        # how much to move
                        * scale

                    ),
                )

            )

            for key_name, component_name, signal, scale in zip(
                'wasd',
                'zxzx',
                '-++-',
                (20, 20, 20, 20),
            )

        }

        ### 

        self.event_handler_map = {

            'home': self.go_to_origin,

            'tab': ( 

                partial(
                    setattr,
                    self,
                    'next_state_name',
                    'visualization_navigation',
                )

            ),

            'mouse1-up': self.on_mouse_release,

        }

    def enter(self):

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

        self.text2d.np.show()

    def exit(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        self.text2d.np.hide()

    def go_to_origin(self):
        self.text2d.np.set_pos(TEXT_ORIGIN)

    def on_mouse_release(self):
        print(get_mouse_pos())

    def update(self):

        if self.next_state_name:

            next_state_name = self.next_state_name
            self.next_state_name = ''

            return next_state_name

        ### move text if the wasd keys are pressed

        w, a, s, d = (is_key_pressed(key_name) for key_name in 'wasd')

        key2movement_op = self.key_name_to_movement_op

        if w and not s:
            key2movement_op['w']()

        elif s and not w:
            key2movement_op['s']()

        if a and not d:
            key2movement_op['a']()

        elif d and not a:
            key2movement_op['d']()
