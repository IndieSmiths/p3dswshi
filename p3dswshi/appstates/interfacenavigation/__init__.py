"""Facility with state where users navigate text and widgets."""

### standard library import
from functools import partial


### local imports

from ...p3dsetup.constants import base, gui_anchor, is_key_pressed

from ...our3rdlibs.text2d import Text2D




text="""
Hello, my friend! We meet again!
It's been a while! Where should we begin?
Feels like forever!

Within my heart are memories
of perfect love that you gave to me.
Oh, I remember!
""".strip()



class InterfaceNavigation:
    """State where users navigate text and widgets to interact with them."""

    def __init__(self):

        self.text2d = Text2D(parent=gui_anchor, text=text)

        text_np = self.text2d.np
        text_np.set_pos(10, 0, 0)

        ###

        x_scale = base.pixel2d.getSx()
        z_scale = base.pixel2d.getSz()
        print(f'{x_scale=}, {z_scale}')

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

                        # amount/scale
                        * (x_scale if component_name == 'x' else z_scale)

                        # multiplier
                        * (2000 if use_multiplier == '1' else 1)

                    ),
                )

            )

            for key_name, component_name, signal, use_multiplier in zip(
                'wasd',
                'zxzx',
                '+--+',
                '1111',
            )

        }

    def enter(self):
        base.accept('home', self.go_to_origin)

    def exit(self):
        base.ignore('home')

    def go_to_origin(self):
        self.text2d.np.set_pos(10, 0, 0)

    def update(self):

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
