"""Facility with file browser panel."""

### standard library imports

from pathlib import Path

from ast import literal_eval

from functools import partial, partialmethod

from itertools import cycle

from math import inf as INFINITY


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker, TextNode, PNMImage, LVecBase4f


### local imports

from ..config import REFS

from ..p3dsetup import (
    MONO_SANS_FONT,
    ICON_FONT,
    NAME_TO_ICON_CHAR_MAP,
    FONT_SCALE,
    Layers2D,
    base,
    is_key_pressed,
    get_mouse_pos,
    gui_anchor_np,
)

from ..pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)

from ..pixel2dnputils.visualsmgmt import NodePath2DVisualsManager

from .newfolderform import new_folder_form




SIZE = (1000, 700)
SLOT_WIDTH = SIZE[0]-20

FOLDER_COLOR = (.0, .4, 1., 1.)
FILE_COLOR = (.2, .2, .2, 1.)

NO_OF_SLOTS = 19

def _get_selector_np():

    img = PNMImage(SLOT_WIDTH, round(FONT_SCALE * 1.5))
    img.alphaFill(.0)
    img.expandBorder(2, 2, 2, 2, LVecBase4f(0., 0., 0., 1.))

    return NodePath2DVisualsManager(img).get_new_nodepath()

SELECTOR_NP = _get_selector_np()
SELECTOR_PM = NodePath2DPosManager(SELECTOR_NP)


folder_first_then_name_sorter = lambda path: (path.is_file(), path.name.lower())

class FileBrowser:
    """State that allos the file system to be browsed and more."""

    def __init__(self):

        ###

        np = self.np = gui_anchor_np.attachNewNode("file browser anchor")
        pm = self.pm = NodePath2DPosManager(self.np)

        np.set_bin('fixed', int(Layers2D.TEMPORARY_PANELS))

        np.detachNode()

        ###

        self.current_dir = Path.home()
        self.dir_contents = []
        self.selected_contents = set()

        ###

        ###

        _bg_cm = CardMaker("file browser bg panel")
        _bg_cm.setFrame(0, SIZE[0], -SIZE[1], 0)

        bg_np = self.bg_np = np.attachNewNode(_bg_cm.generate())
        bg_np.setColor(.7, .7, .7, 1.)

        bg_pm = self.bg_pm = NodePath2DPosManager(bg_np)

        bg_pm.center = (
            base.win.getXSize() // 2,
            (base.win.getYSize() // 2) * -1,
        )

        ###

        title_osct = self.title_osct = (

            OnscreenText(
                parent=np,
                text="File Browser",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, 0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        title_pm = NodePath2DPosManager(title_osct)
        title_pm.topleft = (
            bg_pm.left + 10,
            bg_pm.top - 10,
        )

        ###

        current_dir_osct = self.current_dir_osct = (

            OnscreenText(
                parent=np,
                text=str(self.current_dir.absolute()),
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        current_dir_pm = NodePath2DPosManager(current_dir_osct)

        current_dir_pm.topleft = (
            bg_pm.left + 10,
            title_pm.bottom - 20,
        )

        ###

        nfbnp = self.new_folder_button_np = (
            np.attachNewNode('new folder button')
        )

        text = (
            NAME_TO_ICON_CHAR_MAP['folder']
            + NAME_TO_ICON_CHAR_MAP['chevron-right']
            + NAME_TO_ICON_CHAR_MAP['plus-sign']
        )

        for fg, bg in (

            # normal visual

            (
                FOLDER_COLOR,
                (.8, .8, .8, 1.),
            ),

            # pressed visual

            (
                FOLDER_COLOR,
                (.6, .6, .6, 1.),
            ),

        ):

            OnscreenText(
                parent=nfbnp,
                text=text,
                font=ICON_FONT,
                scale=FONT_SCALE,
                pos=(0, -0), # bottomleft
                fg=fg,
                bg=bg,
                align=TextNode.ALeft,
                mayChange=True,
            )

        nfb_pm = self.new_folder_button_pm = NodePath2DPosManager(nfbnp)

        nfb_pm.topright = (
            bg_pm.right - 15,
            current_dir_pm.bottom - 5,
        )

        ###

        slots_anchor_np = self.slots_anchor_np = (
            np.attachNewNode("slots anchor")
        )

        slots_anchor_pm = self.slots_anchor_pm = (
            NodePath2DPosManager(slots_anchor_np)
        )

        _slot_bg_card = CardMaker("file browser slot bg")
        _slot_bg_card.setFrame(0, SLOT_WIDTH, -round(FONT_SCALE * 1.5), 0)

        self.slot_nps = [

            slots_anchor_np.attachNewNode(_slot_bg_card.generate())
            for _ in range(NO_OF_SLOTS)

        ]

        next_color = cycle((
            (.9, .9, .9, 1.),
            (.8, .8, .8, 1.),
        )).__next__

        for slot_np in self.slot_nps:

            color = next_color()
            slot_np.setColor(*color)
            slot_np.setTag('is_pressed', 'False')
            slot_np.setTag('last_released_time', '0')
            slot_np.setTag('original_color', str(color))

        self.slot_pms = [

            NodePath2DPosManager(slot_np)

            for slot_np in self.slot_nps

        ]

        align_relative_to_each_other(
            self.slot_pms,
            retrieve_pos_from='bottomleft',
            assign_pos_to='topleft',
            offset_pos_by=(0, 0),
        )

        self.slot_oscts_icons = [

            OnscreenText(
                parent=slots_anchor_np,
                text=NAME_TO_ICON_CHAR_MAP['folder'],
                font=ICON_FONT,
                scale=FONT_SCALE,

                # bottomleft
                pos= (
                    slot_pm.left + 2,
                    slot_pm.bottom + 6,
                ),

                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )
        
            for slot_pm in self.slot_pms

        ]

        self.slot_oscts = [

            OnscreenText(
                parent=slots_anchor_np,
                text='|',
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,

                # bottomleft
                pos= (
                    slot_pm.left + 25,
                    slot_pm.bottom + 6,
                ),

                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )
        
            for slot_pm in self.slot_pms

        ]

        slots_anchor_pm.topleft = (
            bg_pm.left + 5,
            current_dir_pm.bottom - FONT_SCALE - 15,
        )

        ###

        selection_osct = self.selection_osct = (

            OnscreenText(
                parent=np,
                text="Selected: -",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, 0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )

        )

        selection_osct_pm = NodePath2DPosManager(selection_osct)

        selection_osct_pm.topleft = (
            slots_anchor_pm.left,
            slots_anchor_pm.bottom - 15,
        )

        ###

        cbnp = self.cancel_button_np = np.attachNewNode('cancel button')
        obnp = self.ok_button_np = np.attachNewNode('ok button')

        for text, bnp in (
            ("Cancel", cbnp),
            ("Ok", obnp),
        ):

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
                    parent=bnp,
                    text=text,
                    font=MONO_SANS_FONT,
                    scale=FONT_SCALE,
                    pos=(0, -0), # bottomleft
                    fg=fg,
                    bg=bg,
                    align=TextNode.ALeft,
                    mayChange=True,
                )


        ###

        cb_pm = self.cancel_button_pm = NodePath2DPosManager(cbnp)
        ob_pm = self.ok_button_pm = NodePath2DPosManager(obnp)

        ob_pm.topright = (
            slots_anchor_pm.right - 5,
            selection_osct_pm.bottom - 15,
        )

        cb_pm.midright = (
            ob_pm.left - 20,
            ob_pm.centery,
        )

        ###

        for button in (cbnp, obnp, nfbnp):

            button.setTag('is_pressed', 'False')
            button.children[1].hide()

        ###
        self.perform_dir_contents_setups()

        ###
        self.exit = self.exit_altogether

        ###

        self.event_handler_map = {
            'mouse1': self.on_mouse_click,
            'mouse1-up': self.on_mouse_release,
            'enter': self.enter_selected_folder,
            'escape': self.cancel,
            'arrow_up': self.go_up,
            'arrow_down': self.go_down,
            'arrow_up-repeat': self.go_up,
            'arrow_down-repeat': self.go_down,
            'page_up-up': self.go_up_many,
            'page_down-up': self.go_down_many,
            'home-up': self.go_to_top,
            'end-up': self.go_to_bottom,
        }

    def perform_dir_contents_setups(self):

        self.dir_contents.clear()

        self.dir_contents.extend(

            (

                self.current_dir.parent,

                *sorted(

                    (
                        item
                        for item in self.current_dir.iterdir()
                        if not item.name.startswith('.')
                    ),

                    key=folder_first_then_name_sorter,

                )

            )

        )

        self.current_dir_osct.setText(str(self.current_dir.absolute()))

        self.selector_index = None

        self.start_index = 0
        self.max_index = len(self.dir_contents) - 1

        self.assign_paths_to_slots()
        self.selected_contents.clear()
        self.perform_selection_change_setups()

    def assign_paths_to_slots(self):

        index = self.start_index
        dir_contents = self.dir_contents

        for slot_osct_icon, slot_osct, slot_pm in (
            zip(self.slot_oscts_icons, self.slot_oscts, self.slot_pms)
        ):

            try:
                path = dir_contents[index]

            except IndexError:
                slot_osct.hide()
                slot_osct_icon.hide()

            else:

                slot_osct.show()
                slot_osct_icon.show()

                text = (

                    '..'
                    if path == self.current_dir.parent
                    else path.name

                )

                is_dir = path.is_dir()

                slot_osct_icon.setText(
                    NAME_TO_ICON_CHAR_MAP['folder' if is_dir else 'file']
                )

                slot_osct_icon.setFg(
                    FOLDER_COLOR
                    if is_dir
                    else FILE_COLOR
                )

                slot_osct.setText(text)

                slot_osct.setTag('path', str(path.absolute()))
                slot_osct.setTag('is_dir', str(is_dir))

                if self.selector_index == index:

                    if not SELECTOR_NP.hasParent():
                        self.slots_anchor_np.attachNewNode(SELECTOR_NP.node())

                    SELECTOR_PM.topleft = (
                        slot_pm.left - 2,
                        slot_pm.top + 2,
                    )

            index += 1

        if self.selector_index is None:
            SELECTOR_NP.detachNode()

    def request(self, user_instruction, on_confirm, on_cancel):

        text = f"File Browser - {user_instruction}"

        max_characters = 80

        if len(text) > max_characters:
            text = text[:max_characters-3] + '...'

        self.title_osct.setText(text)

        self.on_confirm = on_confirm
        self.on_cancel = on_cancel

        REFS.next_state = self

    def enter(self):

        self.perform_dir_contents_setups()

        if hasattr(self, 'to_select'):

            folder_to_select = self.to_select
            del self.to_select
            self.select_folder(folder_to_select)

        if not self.np.hasParent():
            gui_anchor_np.attachNewNode(self.np.node())

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def on_mouse_click(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.bg_pm.collidepoint(x, y):
            return

        if self.ok_button_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.ok_button_np,
                self.ok_button_pm,
                "ok button",
            )

        elif self.cancel_button_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.cancel_button_np,
                self.cancel_button_pm,
                "cancel button",
            )

        elif self.new_folder_button_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.new_folder_button_np,
                self.new_folder_button_pm,
                "new folder button",
            )

        elif self.slots_anchor_pm.collidepoint(x, y):

            for slot_osct, slot_np, slot_pm in (
                zip(self.slot_oscts, self.slot_nps, self.slot_pms)
            ):

                if slot_osct.isHidden(): continue

                if slot_pm.collidepoint(x, y):

                    self.set_watch_pressed_task(
                        slot_np,
                        slot_pm,
                        "path slot",
                    )

                    break

    def set_watch_pressed_task(self, np, pm, name):

        np.setTag('is_pressed', 'True')

        if np not in self.slot_nps:

            np.children[0].hide()
            np.children[1].show()
        
        base.taskMgr.add(

            partial(self.watch_pressed, (np, pm)),

            f"watch pressed {name} in file manager",

        )

    def watch_pressed(self, np_pm_pair, task):

        np, pm = np_pm_pair

        if np.getTag('is_pressed') == 'False':

            if np not in self.slot_nps:

                np.children[0].show()
                np.children[1].hide()

            return task.done

        elif (
            (mouse_pos := get_mouse_pos()) is None
            or not pm.collidepoint(*mouse_pos)
        ):

            np.setTag('is_pressed', 'False')

            if np not in self.slot_nps:

                np.children[0].show()
                np.children[1].hide()

            return task.done

        return task.cont

    def on_mouse_release(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.bg_pm.collidepoint(x, y):
            return

        if self.ok_button_pm.collidepoint(x, y):

            if self.ok_button_np.getTag('is_pressed') == 'True':

                self.ok_button_np.setTag('is_pressed', 'False')
                self.confirm()

        elif self.cancel_button_pm.collidepoint(x, y):

            if self.cancel_button_np.getTag('is_pressed') == 'True':

                self.cancel_button_np.setTag('is_pressed', 'False')
                self.cancel()

        elif self.new_folder_button_pm.collidepoint(x, y):

            if self.new_folder_button_np.getTag('is_pressed') == 'True':

                self.new_folder_button_np.setTag('is_pressed', 'False')

                new_folder_form.prepare(self.current_dir)
                self.exit = self.exit_to_folder_creation_form
                REFS.next_state = new_folder_form

        elif self.slots_anchor_pm.collidepoint(x, y):

            for slot_osct, slot_np, slot_pm in (
                zip(self.slot_oscts, self.slot_nps, self.slot_pms)
            ):

                if slot_osct.isHidden(): continue

                if slot_pm.collidepoint(x, y):

                    if slot_np.getTag('is_pressed') == 'True':

                        released_time = base.clock.getFrameTime()

                        last_released_time = (

                            literal_eval(
                                slot_np.getTag('last_released_time')
                            )

                        )

                        slot_np.setTag('is_pressed', 'False')

                        delta_t = released_time - last_released_time

                        if (
                            delta_t < .5
                            and slot_osct.getTag('is_dir') == 'True'
                        ):

                            self.current_dir = Path(slot_osct.getTag('path'))
                            self.perform_dir_contents_setups()

                            slot_np.setTag('last_released_time', '0')

                        else:

                            slot_np.setTag(
                                'last_released_time',
                                str(released_time)
                            )

                            ###

                            for index, path in enumerate(self.dir_contents):

                                if (
                                    slot_osct.getTag('path')
                                    == str(path.absolute())
                                ):
                                    break

                            if index != 0:

                                current_index = index

                                if self.selector_index is None:
                                    previous_index = index

                                else:
                                    previous_index = self.selector_index

                                self.selector_index = index

                                if is_key_pressed('shift'):

                                    a, b = sorted(
                                        (previous_index, current_index)
                                    )

                                    self.selected_contents.update(
                                        self.dir_contents[a:b+1]
                                    )

                                elif is_key_pressed('control'):

                                    self.selected_contents.discard(
                                        self.dir_contents[index]
                                    )

                                else:

                                    self.selected_contents.clear()
                                    self.selected_contents.add(
                                        self.dir_contents[current_index]
                                    )

                                if not SELECTOR_NP.hasParent():

                                    (
                                        self
                                        .slots_anchor_np
                                        .attachNewNode(SELECTOR_NP.node())
                                    )

                                SELECTOR_PM.topleft = (
                                    slot_pm.left - 2,
                                    slot_pm.top + 2,
                                )

                    break

        self.perform_selection_change_setups()

    def update(self):
        pass

    def exit_altogether(self):

        self.np.detachNode()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def exit_to_folder_creation_form(self):

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        self.exit = self.exit_altogether

    def confirm(self):
        self.on_confirm(tuple(self.selected_contents))

    def cancel(self):
        self.on_cancel()

    def move_selector(self, steps):

        if self.selector_index is None:

            if steps == -INFINITY:

                self.selector_index = 0

                previous_index = 1
                current_index = 1

            elif steps == INFINITY:

                self.selector_index = self.max_index

                previous_index = 1
                current_index = self.max_index

            elif steps == -1:

                self.selector_index = self.max_index

                previous_index = 1
                current_index = self.max_index

            elif steps == 1:

                self.selector_index = 0

                previous_index = 1
                current_index = 1

            elif steps > 0:

                self.selector_index = min(steps, self.max_index)

                previous_index = 1
                current_index = self.selector_index

            elif steps < 0:

                self.selector_index = max(self.max_index + steps, 0)

                previous_index = self.max_index
                current_index = self.selector_index

            else:
                raise ValueError(f"Steps must be integer != 0, not {steps}")

        else:

            previous_index = self.selector_index

            self.selector_index = (

                max(
                    0,
                    min(self.selector_index + steps, self.max_index),
                )

            )

            current_index = self.selector_index if self.selector_index > 0 else 1

        ###

        if is_key_pressed('shift'):

            a, b = sorted((previous_index, current_index))
            self.selected_contents.update(self.dir_contents[a:b+1])

        else:

            self.selected_contents.clear()
            self.selected_contents.add(self.dir_contents[current_index])

        ###
        self._perform_selecting_setups()

    def _perform_selecting_setups(self):

        end = self.start_index + NO_OF_SLOTS

        if self.selector_index not in range(self.start_index, end):

            if self.selector_index < self.start_index:
                diff = self.selector_index - self.start_index

            else:
                diff = self.selector_index - (end - 1)

            self.start_index += diff

            if self.selector_index == 0:
                self.selector_index = 1

            self.assign_paths_to_slots()

        else:

            if self.selector_index == 0:
                self.selector_index = 1

            for index, slot_pm in enumerate(self.slot_pms, self.start_index):


                if index == self.selector_index:

                    if not SELECTOR_NP.hasParent():
                        self.slots_anchor_np.attachNewNode(SELECTOR_NP.node())

                    SELECTOR_PM.topleft = (
                        slot_pm.left - 2,
                        slot_pm.top + 2,
                    )

        ###
        self.perform_selection_change_setups()

    def perform_selection_change_setups(self):

        ### change color of slots

        index = self.start_index
        dir_contents = self.dir_contents

        for slot_osct, slot_np in zip(self.slot_oscts, self.slot_nps):

            if Path(slot_osct.getTag('path')) in self.selected_contents:

                slot_np.setColor(*(.0, .0, 1., 1.))
                slot_osct.setFg((.9, .9, .9, 1.))


            else:

                slot_np.setColor(*literal_eval(slot_np.getTag('original_color')))
                slot_osct.setFg((.1, .1, .1, 1.))

            index += 1

        ### update text of selection osct

        text = ':'.join(

            path.name

            for path in sorted(
                self.selected_contents,
                key=folder_first_then_name_sorter,
            )

        )

        if not text:
            text = '-'

        max_characters = 80

        if len(text) > max_characters:
            text = text[:max_characters-3] + '...'

        self.selection_osct.setText(f"Selected: {text}")


    go_up = partialmethod(move_selector, -1)
    go_down = partialmethod(move_selector, 1)

    go_up_many = partialmethod(move_selector, -NO_OF_SLOTS)
    go_down_many = partialmethod(move_selector, NO_OF_SLOTS)

    go_to_top = partialmethod(move_selector, -INFINITY)
    go_to_bottom = partialmethod(move_selector, INFINITY)

    def select_folder(self, folder_to_select):

        for index, path in enumerate(self.dir_contents):

            if path == folder_to_select:

                self.selected_contents.clear()
                self.selected_contents.add(self.dir_contents[index])
                self.selector_index = index
                self._perform_selecting_setups()

                break

    def enter_selected_folder(self):

        if len(self.selected_contents) == 1:

            path = tuple(self.selected_contents)[0]

            if path.is_dir():

                self.current_dir = path
                self.perform_dir_contents_setups()
