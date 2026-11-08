"""Facility with state for typing text inside the entry."""

### standard library imports

from string import digits, ascii_letters

from functools import partialmethod

from math import inf as INFINITY


### third-party imports

from panda3d.core import (
    CardMaker,
    PNMImage,
    PNMTextMaker,
    Filename,
    LVecBase4f,
)


### local imports

from ...config import REFS

from ...p3dsetup import (
    base,
    gui_anchor_np,
    get_mouse_pos,
    enable_keystroke_events,
    disable_keystroke_events,
    Layers2D,
    FIXED_WIDTH_FONT,
    MONO_SANS_FONT_PATH,
    FONT_SCALE,
)

from ...pixel2dutils.nodepathpositioning import (
    NodePath2DPosManager,
    align_relative_to_each_other,
    move_leaf_nodes,
)

from ...pixel2dutils.nodepathmaker import NODEPATH_MAKER_MAP



## allowed characters

ALLOWED_CHARS = frozenset((

    ### digits so users can form any number
    *digits,

    ### ascii letters for more complex expressions
    *ascii_letters,

    ### characters used to type operators
    *"=+-/*%<>",

    ### '.' dot to mark the decimal point of floats
    ".",

    ### parentheses to help form complex numerical expressions,
    ### including some function calls
    *"()",

    ### brackets representing sequences (for instance:
    ### 'mean([33, 47, 22])'
    *"[]",

    ### comma to also help with function calls with multiple
    ### arguments
    ",",

    ### space character, to improve readability when
    ### writing complex expressions
    " ",

    ### underscore to allow for the usage of underscore in
    ### numerical literals which is possible since Python
    ### 3.6 (for instance: 100_000, 0x_FF_FF_FF_FF)
    "_",

    ### quotes are also needed in order to type expressions
    ### like "int('0xff', 16)", "int('0b011', 2)", etc.
    "'",
    '"',

))



def _get_char_maker_map():

    tm = PNMTextMaker(Filename(str(MONO_SANS_FONT_PATH)), 0)
    tm.setPixelSize(FONT_SCALE)
    tm.setFg(LVecBase4f(.1, .1, .1, 1.))

    height = round(FONT_SCALE * 1.7)

    char_maker_map = {}

    for char in ALLOWED_CHARS:

        img = PNMImage(tm.calcWidth(char), height)
        img.alphaFill(0.)

        tm.generateInto(char, img, 0, FONT_SCALE)
        char_maker_map[char] = NODEPATH_MAKER_MAP[img]

    return char_maker_map


CHAR_MAKERS_MAP = _get_char_maker_map()


##

_tcc = CardMaker("text cursor card")

_tcc.setFrame(0, 2, -FONT_SCALE, 0)
_tcc.setColor(.0, .0, .0, 1.)

_tcc_node = _tcc.generate()



class IntFloatEntryTypingState:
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
            'arrow_left': self.move_cursor_left,
            'arrow_right': self.move_cursor_right,
            'home': self.move_cursor_to_beginning,
            'end': self.move_cursor_to_end,
            'arrow_left-repeat': self.move_cursor_left,
            'arrow_right-repeat': self.move_cursor_right,
            'mouse1-up': self.on_mouse_release,

        }

        self.chars = []

        self.np = None

        self.cursor_index = 0

        self.char_nps = []
        self.char_pms = []

    def prepare(self, int_float_entry, fallback_state):

        self.int_float_entry = int_float_entry
        self.base_value = int_float_entry.value

        self.clamp_max = int_float_entry.clamp_max
        self.clamp_min = int_float_entry.clamp_min

        self.fallback_state = fallback_state

    def enter(self):

        int_float_entry = self.int_float_entry

        ###

        int_float_entry.hide_body_contents()

        if self.np is None:

            self.np = gui_anchor_np.attachNewNode('typing branch')
            self.pm = NodePath2DPosManager(self.np)

            self.np.set_bin('fixed', int(Layers2D.TWO))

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

        chars.extend(str(int_float_entry.value))

        for char in chars:

            char_np = CHAR_MAKERS_MAP[char].attach_new_node_to_parent(chars_np)
            char_nps.append(char_np)
            char_pms.append(NodePath2DPosManager(char_np))

        align_relative_to_each_other(
            char_pms,
            retrieve_pos_from='bottomright',
            assign_pos_to='bottomleft',
            offset_pos_by=(3, 0),
        )

        body_pm = self.body_pm = int_float_entry.bg_pm

        if chars:
            self.chars_pm.topleft = (body_pm.left + 2, body_pm.top)

        self.cursor_pm.centery = body_pm.centery

        self.cursor_index = len(chars)
        self.reposition_cursor()

        ###

        enable_keystroke_events()

        base.taskMgr.doMethodLater(
            .5,
            self.blink_text_cursor,
            'Blink text cursor',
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
                cursor_pm.right = char_pm.left - 1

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

        self.int_float_entry.show_body_contents()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def insert_text(self, keyname):

        if keyname not in ALLOWED_CHARS:
            return

        ###

        cursor_index = self.cursor_index

        self.chars.insert(cursor_index, keyname)

        char_np = (
            CHAR_MAKERS_MAP[keyname].attach_new_node_to_parent(self.chars_np)
        )

        char_pm = NodePath2DPosManager(char_np)

        cursor_pm = self.cursor_pm

        char_pm.left = cursor_pm.left
        char_pm.top = self.body_pm.top

        self.char_nps.insert(cursor_index, char_np)
        self.char_pms.insert(cursor_index, char_pm)

        align_relative_to_each_other(
            self.char_pms,
            retrieve_pos_from='bottomright',
            assign_pos_to='bottomleft',
            offset_pos_by=(3, 0),
        )

        cursor_pm.left = char_pm.right + 3

        self.cursor_index += 1
        self.reposition_cursor()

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
                offset_pos_by=(3, 0),
            )

        self.cursor_index = previous_index
        self.reposition_cursor()

    def finish_editing(self):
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
                offset_pos_by=(3, 0),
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
            REFS.next_state = self.fallback_state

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
            



typing_state = IntFloatEntryTypingState()
