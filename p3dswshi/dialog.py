"""Facility for general-purpose dialogs."""

### standard library imports

from functools import partial

from textwrap import fill


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode, PNMImage


### local imports

from .config import REFS

from .p3dsetup import (
    MONO_SANS_FONT,
    FONT_SCALE,
    Layers2D,
    base,
    get_mouse_pos,
    gui_anchor_np,
)

from .ourstdlibs.factorydict import FactoryDict

from .pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)

from .pixel2dnputils.visualstools import PANEL_BG_NP_GETTER_MAP



def _get_bg_np_pm_pair(args):

    np = PANEL_BG_NP_GETTER_MAP[args]()
    pm = NodePath2DPosManager(np)

    return (np, pm)


BG_NP_PM_MAP = FactoryDict(_get_bg_np_pm_pair)

WORDWRAP_CHAR_QUANTITY = 120


class DialogManager:

    def __init__(self):

        np = self.np = gui_anchor_np.attachNewNode("general purpose dialog")

        np.set_bin('fixed', Layers2D.DIALOGS)
        np.detachNode()

        ###

        self.bg_anchor_np = np.attachNewNode("background anchor")
        self.bg_anchor_pm = NodePath2DPosManager(self.bg_anchor_np)

        ###

        self.fg_anchor_np = np.attachNewNode("foreground anchor")
        self.fg_anchor_pm = NodePath2DPosManager(self.fg_anchor_np)

        ###

        message_osct = self.message_osct = (

            OnscreenText(
                parent=self.fg_anchor_np,
                text="Dialog message",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, 0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        self.message_osct_pm = NodePath2DPosManager(message_osct)

        ###

        ###

        self.buttons_anchor_np = self.fg_anchor_np.attachNewNode("buttons anchor")
        self.buttons_anchor_pm = NodePath2DPosManager(self.buttons_anchor_np)

        self.button_data_tuples = []

        ###

        ###

        self.event_handler_map = {
            'mouse1': self.on_mouse_click,
            'mouse1-up': self.on_mouse_release,
        }

    def request(

        self,

        value_receiver_func,

        message,
        buttons=None,
        dismissable=False,

    ):

        self.value_receiver_func = value_receiver_func

        wordwrapped_text = fill(message, WORDWRAP_CHAR_QUANTITY)
        self.message_osct.setText(wordwrapped_text)

        self.dismissable = dismissable

        if dismissable:
            self.event_handler_map['escape'] = self.dismiss

        if buttons is None:

            buttons = (
                ("Ok", True),
            )

        buttons_anchor_np = self.buttons_anchor_np

        button_data_tuples = self.button_data_tuples

        for button_text, button_value in buttons:

            button_np = (
                buttons_anchor_np.attachNewNode(f"{button_text!r} button")
            )

            button_pm = NodePath2DPosManager(button_np)

            button_data_tuples.append(

                (
                    button_np,
                    button_pm,
                    button_text,
                    button_value,
                )

            )

            for fg, bg in (

                # normal visual

                (
                    (.1, .1, .1, 1.),
                    (.8, .8, .8, 1.),
                ),

                # pressed visual

                (
                    (.1, .1, .1, 1.),
                    (.6, .6, .6, 1.),
                ),

            ):

                OnscreenText(
                    parent=button_np,
                    text=button_text,
                    font=MONO_SANS_FONT,
                    scale=FONT_SCALE,
                    pos=(0, -0), # bottomleft
                    fg=fg,
                    bg=bg,
                    align=TextNode.ALeft,
                    mayChange=True,
                )

        for np, *_ in button_data_tuples:

            np.setTag('is_pressed', 'False')
            np.children[1].hide()

        align_relative_to_each_other(
            [a_tuple[1] for a_tuple in button_data_tuples],
            retrieve_pos_from='midright',
            assign_pos_to='midleft',
            offset_pos_by=(10, 0),
        )

        self.buttons_anchor_pm.midtop = (
            self.message_osct_pm.centerx,
            self.message_osct_pm.bottom - 20,
        )

        self.fg_anchor_pm.center = (
            base.win.getXSize() // 2,
            -(base.win.getYSize() // 2),
        )

        ###
        width, height = map(round, self.fg_anchor_pm.size)

        width += 20
        height += 20

        bg_color = (.9, .9, .9)

        bg_np, bg_pm = BG_NP_PM_MAP[(width, height, bg_color)]

        self.bg_np = bg_np
        self.bg_pm = bg_pm

        self.bg_anchor_np.attachNewNode(bg_np.node())
        self.bg_anchor_pm.center = self.fg_anchor_pm.center

        ###
        REFS.next_state = self

    def on_mouse_click(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.bg_pm.collidepoint(x, y):
            return

        for np, pm, button_text, _ in self.button_data_tuples:

            if pm.collidepoint(x, y):

                self.set_watch_pressed_task(
                    np,
                    pm,
                    button_text,
                )

                break

    def set_watch_pressed_task(self, np, pm, name):

        np.setTag('is_pressed', 'True')

        np.children[0].hide()
        np.children[1].show()
        
        base.taskMgr.add(

            partial(self.watch_pressed, (np, pm)),

            f"watch pressed {name} in dialog",

        )

    def watch_pressed(self, np_pm_pair, task):

        np, pm = np_pm_pair

        if np.getTag('is_pressed') == 'False':

            np.children[0].show()
            np.children[1].hide()

            return task.done

        elif (
            (mouse_pos := get_mouse_pos()) is None
            or not np.hasParent()
            or not pm.collidepoint(*mouse_pos)
        ):

            if np.hasParent():

                np.setTag('is_pressed', 'False')

                np.children[0].show()
                np.children[1].hide()

            return task.done

        return task.cont

    def on_mouse_release(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.bg_pm.collidepoint(x, y):

            if self.dismissable:
                self.dismiss()

            return

        for np, pm, _, button_value in self.button_data_tuples:

            if (
                pm.collidepoint(x, y)
                and np.getTag('is_pressed') == 'True'
            ):

                np.setTag('is_pressed', 'False')
                self.value_receiver_func(button_value)

                break

    def enter(self):

        gui_anchor_np.attachNewNode(self.np.node())

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)


    def update(self):
        pass

    def dismiss(self):
        self.value_receiver_func(None)

    def exit(self):

        self.np.detachNode()
        self.bg_np.detachNode()

        button_data_tuples = self.button_data_tuples

        while button_data_tuples:

            np, *_ = button_data_tuples.pop()
            np.removeNode()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        if 'escape' in self.event_handler_map:
            del self.event_handler_map['escape']
