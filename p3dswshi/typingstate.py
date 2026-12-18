"""Facility with state for typing text inside the entry."""

### standard library imports

from functools import partialmethod

from math import inf as INFINITY

from unicodedata import lookup

from string import whitespace


### third-party imports

from panda3d.core import (
    CardMaker,
    PNMImage,
    PNMTextMaker,
    Filename,
    LVecBase4f,
)


### local imports

from .config import REFS

from .p3dsetup import (
    base,
    gui_anchor_np,
    get_mouse_pos,
    enable_keystroke_events,
    disable_keystroke_events,
    Layers2D,
    MONO_SANS_FONT_PATH,
    FONT_SCALE,
)

from .pixel2dnputils.posmgmt import (
    NodePath2DPosManager,
    align_relative_to_each_other,
    move_leaf_nodes,
)

from .pixel2dnputils.visualsmgmt import NodePath2DVisualsManager

from .ourstdlibs.factorydict import FactoryDict



_tm = PNMTextMaker(Filename.from_os_specific(str(MONO_SANS_FONT_PATH)), 0)
_tm.setPixelSize(FONT_SCALE)
_tm.setFg(LVecBase4f(.1, .1, .1, 1.))
_char_height = round(FONT_SCALE * 1.7)


def _get_nodepath_visuals_manager_for_given_char(char):

    img = PNMImage(_tm.calcWidth(char), _char_height)
    img.alphaFill(0.)

    _tm.generateInto(char, img, 0, FONT_SCALE)

    char_visual_manager = NodePath2DVisualsManager(img)

    return char_visual_manager


CHAR_VISUALS_MANAGER_MAP = (
    FactoryDict(_get_nodepath_visuals_manager_for_given_char)
)

##

_tcc = CardMaker("text cursor card")

_tcc.setFrame(0, 2, -FONT_SCALE, 0)
_tcc.setColor(.0, .0, .0, 1.)

_tcc_node = _tcc.generate()

##

FORBIDDEN_CHARS = (

    frozenset((

        ### keys that have other functions

        *set(

            lookup(name)

            for name in (
                'escape',
                'backspace',
                'delete',
            )

        ),

        ### whitespace except for the space character
        *(set(whitespace) - {' '})

    ))

)



class TypingState:
    """Allows user to type value/expressions inside the entry."""

    def __init__(self):
        """Define and store event handler map."""

        self.event_handler_map = {

            'keystroke': self.insert_text,
            'enter': self.finish_editing,
            'escape': self.finish_editing,
            'backspace': self.remove_previous,
            'backspace-repeat': self.remove_previous,
            'delete': self.remove_next,
            'delete-repeat': self.remove_next,
            'arrow_left': self.move_cursor_left,
            'arrow_right': self.move_cursor_right,
            'arrow_left-repeat': self.move_cursor_left,
            'arrow_right-repeat': self.move_cursor_right,
            'home': self.move_cursor_to_beginning,
            'end': self.move_cursor_to_end,
            'mouse1-up': self.on_mouse_release,

        }

        self.chars = []

        self.np = None

        self.cursor_index = 0

        self.char_nps = []
        self.char_pms = []

    def prepare(

        self,

        text,
        body_pm,
        fallback_state,
        text_receiver_func,

        text_filter=lambda text: text,
        on_entry=lambda: None,
        on_exit=lambda: None,

    ):

        self.text = text
        self.body_pm = body_pm
        self.fallback_state = fallback_state
        self.text_receiver_func = text_receiver_func

        self.text_filter = text_filter
        self.on_entry = on_entry
        self.on_exit = on_exit

    def enter(self):

        self.on_entry()

        ###

        if self.np is None:

            self.np = gui_anchor_np.attachNewNode('typing branch')
            self.pm = NodePath2DPosManager(self.np)

            self.np.set_bin('fixed', Layers2D.TYPED_TEXT)

            self.cursor_np = self.np.attachNewNode(_tcc_node)
            self.cursor_pm = NodePath2DPosManager(self.cursor_np)

            self.chars_np = self.np.attachNewNode("chars anchor")
            self.chars_pm = NodePath2DPosManager(self.chars_np)

        else:
            gui_anchor_np.attachNewNode(self.np.node())

        np = self.np
        pm = self.pm

        char_nps = self.char_nps
        chars_np = self.chars_np
        char_pms = self.char_pms

        chars = self.chars

        chars.extend(self.text)

        for char in chars:

            char_np = (
                CHAR_VISUALS_MANAGER_MAP[char]
                .attach_new_node_to_parent(chars_np)
            )

            char_nps.append(char_np)
            char_pms.append(NodePath2DPosManager(char_np))

        align_relative_to_each_other(
            char_pms,
            retrieve_pos_from='bottomright',
            assign_pos_to='bottomleft',
            offset_pos_by=(1, 0),
        )

        body_pm = self.body_pm

        if chars:
            self.chars_pm.topleft = (body_pm.left + 2, body_pm.top)

        self.cursor_pm.centery = body_pm.centery

        self.cursor_index = len(chars)
        self.reposition_cursor()

        ###

        enable_keystroke_events()

        self.blinking_task = (

            base.taskMgr.doMethodLater(
                .5,
                self.blink_text_cursor,
                'Blink text cursor',
            )

        )

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def reposition_cursor(self):

        cursor_pm = self.cursor_pm

        body_left = self.body_pm.left

        if self.chars:

            cursor_index = self.cursor_index

            if cursor_index < len(self.chars):

                char_pm = self.char_pms[cursor_index]
                cursor_pm.right = char_pm.left

            else:
                cursor_pm.left = self.char_pms[-1].right + 3

        else:
            cursor_pm.left = body_left + 2

        ###
        body_right = self.body_pm.right

        ### ensure inside body_pm

        x_diff = 0

        if cursor_pm.left < body_left:
            x_diff = body_left - cursor_pm.left + 2

        elif cursor_pm.right > body_right:
            x_diff = body_right - cursor_pm.right - 2

        if x_diff:
            move_leaf_nodes(self.np, x_diff, 0)

        ###

        for np, pm in zip(self.char_nps, self.char_pms):

            if (
                pm.left < body_left
                or pm.right > body_right
            ):
                np.hide()

            else:
                np.show()

    def yield_visible_chars_np_pm_pairs(self):

        body_left = self.body_pm.left
        body_right = self.body_pm.right

        for np, pm in zip(self.char_nps, self.char_pms):

            if not (
                pm.left < body_left
                or pm.right > body_right
            ):
                yield (np, pm)

    def exit(self):

        self.chars.clear()
        self.cursor_index = 0

        ###

        self.np.detachNode()

        for pm in self.char_pms:
            pm.delete_references()

        for np in self.char_nps:
            np.removeNode()

        self.char_nps.clear()
        self.char_pms.clear()

        ###

        disable_keystroke_events()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

        self.on_exit()

    def insert_text(self, text):

        ### pre filter forbidden chars out
        text = ''.join(char for char in text if char not in FORBIDDEN_CHARS)

        ### use custom given filter
        text = self.text_filter(text)

        if not text:
            return

        ###

        chars = self.chars
        chars_np = self.chars_np
        char_nps = self.char_nps
        char_pms = self.char_pms
        body_top = self.body_pm.top
        cursor_pm = self.cursor_pm
        reposition_cursor = self.reposition_cursor

        for char in text:

            cursor_index = self.cursor_index

            chars.insert(cursor_index, char)

            char_np = (
                CHAR_VISUALS_MANAGER_MAP[char]
                .attach_new_node_to_parent(chars_np)
            )

            char_pm = NodePath2DPosManager(char_np)

            char_pm.left = cursor_pm.left
            char_pm.top = body_top

            char_nps.insert(cursor_index, char_np)
            char_pms.insert(cursor_index, char_pm)

            align_relative_to_each_other(
                char_pms,
                retrieve_pos_from='bottomright',
                assign_pos_to='bottomleft',
                offset_pos_by=(1, 0),
            )

            cursor_pm.left = char_pm.right + 1

            self.cursor_index += 1

            reposition_cursor()

    def remove_previous(self):

        cursor_index = self.cursor_index

        if cursor_index == 0:
            return

        ###

        previous_index = cursor_index - 1

        self.chars.pop(previous_index)

        char_pm = self.char_pms.pop(previous_index)
        char_np = self.char_nps.pop(previous_index)

        char_pm.delete_references()
        char_np.removeNode()

        if self.chars:

            align_relative_to_each_other(
                self.char_pms,
                retrieve_pos_from='bottomright',
                assign_pos_to='bottomleft',
                offset_pos_by=(1, 0),
            )

        self.cursor_index = previous_index
        self.reposition_cursor()

    def finish_editing(self):

        self.text_receiver_func(''.join(self.chars))
        REFS.next_state = self.fallback_state

    def remove_next(self):

        if not self.chars or self.cursor_index == len(self.chars):
            return

        cursor_index = self.cursor_index

        self.chars.pop(cursor_index)

        char_pm = self.char_pms.pop(cursor_index)
        char_np = self.char_nps.pop(cursor_index)

        char_pm.delete_references()
        char_np.removeNode()

        if self.chars:

            align_relative_to_each_other(
                self.char_pms,
                retrieve_pos_from='bottomright',
                assign_pos_to='bottomleft',
                offset_pos_by=(1, 0),
            )

            if cursor_index == 0:
                self.chars_pm.left = self.cursor_pm.right + 1

        self.reposition_cursor()

    def update(self):
        pass

    def blink_text_cursor(self, task):

        if not self.np.hasParent():
            return task.done

        ###

        if self.cursor_np.isHidden():
            self.cursor_np.show()

        else:
            self.cursor_np.hide()

        ###
        return task.again

    def move_cursor(self, steps):

        chars = self.chars

        no_of_chars = len(chars)

        ### return earlier if there's no chars

        if not no_of_chars:
            return


        ###

        cursor_index = self.cursor_index
        new_index = max(min(cursor_index + steps, no_of_chars), 0)

        ### if there's nowhere else to move (cursor is at one of the
        ### edges of text and trying to go beyond it), exit earlier
        ### too

        if new_index == cursor_index:
            return

        ### otherwise, update cursor index and reposition it

        self.cursor_index = new_index
        self.reposition_cursor()


    move_cursor_left = partialmethod(move_cursor, -1)
    move_cursor_right = partialmethod(move_cursor, 1)
    move_cursor_to_beginning = partialmethod(move_cursor, -INFINITY)
    move_cursor_to_end = partialmethod(move_cursor, INFINITY)

    def on_mouse_release(self):

        if (
            (mouse_pos := get_mouse_pos()) is None
            or not self.body_pm.collidepoint(*mouse_pos)
        ):

            self.finish_editing()
            return

        if not self.chars:
            return

        x = mouse_pos[0]

        closest_centerx_pm = (

            sorted(
                self.yield_visible_chars_np_pm_pairs(),
                key=lambda pair: abs(pair[1].centerx - x),
            )

        )[0][1]

        index = (

            next(

                i

                for i, pm in enumerate(self.char_pms)

                if pm is closest_centerx_pm

            )

        )

        self.cursor_index = (
            index
            if closest_centerx_pm.centerx > x
            else index + 1
        )

        self.reposition_cursor()

