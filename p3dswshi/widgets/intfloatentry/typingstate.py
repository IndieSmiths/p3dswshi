"""Facility with state for typing text inside the entry."""

### standard library imports
from string import digits, ascii_letters


### third-party imports
from panda3d.core import CardMaker, TextNode


### local imports

from ...config import REFS

from ...p3dsetup import (
    base,
    enable_keystroke_events,
    disable_keystroke_events,
    FIXED_WIDTH_FONT,
)

from ...pixel2dutils.nodepathpositioning import (
    NodePath2DPosManager,
    align_relative_to_each_other,
)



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

def _get_text_node_generator(char):

    tn = TextNode(f"text node for {char!r} char")
    tn.setText(char)
    tn.setFont(FIXED_WIDTH_FONT)
    tn.setTextColor(.1, .1, .1, 1.)
    tn.setTextScale(20)

    return tn.generate


GENERATE_FUNCTION_MAP = {

    char: _get_text_node_generator(char)

    for char in ALLOWED_CHARS
    if char != ' '

}

_cm = CardMaker("space char card")
_cm.setFrame(0, 10, -20, 0)

GENERATE_FUNCTION_MAP[' '] = _cm.generate



class IntFloatEntryTypingState:
    """Allows user to type value/expressions inside the entry."""

    def __init__(self):
        """Define and store event handler map."""

        self.event_handler_map = {

            'keystroke': self.insert_text,
            'enter': self.finish_editing,
            'backspace': self.remove_previous,
            'delete': self.remove_next,

        }

        self.text = []

    def prepare(self, int_float_entry, fallback_state):

        self.int_float_entry = int_float_entry
        self.base_value = int_float_entry.value

        self.clamp_max = int_float_entry.clamp_max
        self.clamp_min = int_float_entry.clamp_min

        self.fallback_state = fallback_state

        ###

        int_float_entry.hide_body_contents()

        self.text.clear()
        self.text.extend(str(int_float_entry.value))

        body_pm = self.body_pm = int_float_entry.bg_pm

        np = self.np = int_float_entry.np.attachNewNode('typing branch')
        pm = self.pm = NodePath2DPosManager(np)

        char_nps = self.char_nps = []
        char_pms = self.char_pms = []

        for char in self.text:

            char_np = np.attachNewNode(GENERATE_FUNCTION_MAP[char]())
            char_nps.append(char_np)
            char_pms.append(NodePath2DPosManager(char_np))

        align_relative_to_each_other(
            char_pms,
            retrieve_pos_from='bottomright',
            assign_pos_to='bottomleft',
            offset_pos_by=(3, 0),
        )

        pm.midleft = (body_pm.left, body_pm.centery)


    def enter(self):

        enable_keystroke_events()

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def exit(self):

        disable_keystroke_events()

        self.int_float_entry.show_body_contents()

        for event_name in self.event_handler_map:
            base.ignore(event_name)

    def insert_text(self, keyname):

        if keyname in ALLOWED_CHARS:
            print(f"{keyname!r}")

    def finish_editing(self):
        REFS.next_state = self.fallback_state

    def remove_previous(self):
        pass

    def remove_next(self):
        pass

    def update(self):
        pass


typing_state = IntFloatEntryTypingState()
