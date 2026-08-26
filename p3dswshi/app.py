"""Facility with 3D level editor."""

### standard library import
from functools import partial


### third-party import
from direct.task import Task


### local imports

from .p3dsetup.constants import base

from .text2d import Text2D



text = """
Hello my friend, we meet again!
It's been a while!
Where should we begin?
Feels like forever!
""".strip()



def run():

    ###
    text2d = Text2D(text)

    ###
    base.accept('escape', base.userExit)

    ###

    sx = base.pixel2d.getSx()
    sz = base.pixel2d.getSz()

    key_name_to_movement_op = {

        key_name: (

            partial(

                getattr(base.camera2d, f'set_{component_name}'),
                base.camera2d,

                # delta

                (
                    (1 if signal == '+' else -1) # increment/decrement
                    * (sx if component_name == 'x' else sz) # amount/scale
                    * (20 if use_multiplier == '1' else 1) # multiplier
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

    is_down = base.mouseWatcherNode.is_button_down

    def move_task(task):

        w,a,s,d = (is_down(key_name) for key_name in 'wasd')

        if w and not s:
            key_name_to_movement_op['w']()

        elif s and not w:
            key_name_to_movement_op['s']()

        if a and not d:
            key_name_to_movement_op['a']()

        elif d and not a:
            key_name_to_movement_op['d']()

        return Task.cont


    base.taskMgr.add(move_task)

    ###

    def go_to_origin_action():
        base.camera2d.set_pos(0, 0, 0)

    base.accept('home', go_to_origin_action)


    ###
    base.run()
