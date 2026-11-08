"""Useful constants."""

### standard library imports
from string import digits, ascii_letters



## characters allowed when typing text on the int float entry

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
