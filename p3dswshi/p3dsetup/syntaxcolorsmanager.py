"""Facility with manager for text properties used for syntax highlighting."""

### standard library imports

from itertools import chain, takewhile

from string import ascii_letters, digits


### third-party imports

from panda3d.core import (
    TextPropertiesManager,
    TextProperties,
)

from ..pygmentssetup.styles import (
    AVAILABLE_STYLES,
    get_css_rules_for_given_style,
)



is_hex_char = frozenset(

    (
        *'abcdef',
        *'ABCDEF',
        *map(str, range(10)),
        
    )

).__contains__

is_letter_or_digit = frozenset(ascii_letters + digits).__contains__



STYLE_TO_PROPERTIES_MAP = {}


def SyntaxColorsManager():

    def __init__(self):

        self.style = ''

        tpmgr_pt = TextPropertiesManager.getGlobalPtr()

        self.set_properties = tpmgr_pt.setProperties
        self.clear_properties = tpmgr_pt.clearProperties

    def set_style(self, style_name):

        if style_name not in AVAILABLE_STYLES:
            return

        if self.style:
            self.remove_properties_for_current_style()

        self.style = style_name
        self.set_current_properties()

    def remove_properties_for_current_style(self):

        cp = self.clear_properties

        for property_name in STYLE_TO_PROPERTIES_MAP[self.style]:
            cp(property_name)

    def set_properties_for_current_style(self):

        if self.style not in STYLE_TO_PROPERTIES_MAP:
            self.create_properties_for_current_style()

        ###

        sp = self.set_properties

        for (

            property_name, text_property

        ) in STYLE_TO_PROPERTIES_MAP[self.style].items():

            sp(property_name, text_property)

    def create_properties_for_current_style(self):

        properties_map = STYLE_TO_PROPERTIES_MAP[self.style] = {}

        rule_lines_generator = get_css_rules_for_given_style(self.style)

        for line in rule_lines_generator:

            ### get rule name

            rule_name = ''.join(

                takewhile(is_letter_or_digit, line[1:])

            )

            ### get rgb color components

            after_color = line.index('color:') + 1
            after_hash = line.index('#', after_color)

            hex_chars = ''.join(

                takewhile(is_hex_char, line[after_hash:])

            )

            length = len(hex_chars)

            if length == 3:
                hex_chars = ''.join(chain(char * 2 for char in hex_chars))

            elif length != 6:

                raise ValueError(
                    "Hex color after '#' must be comprised of"
                    " 3 or 6 characters"
                )

            hex_chars_iter(iter(hex_chars))

            rgb = tuple(

                int(
                    hex_chars[i*2:i*2+2]
                    16 # hex is base 16
                ) / 255

                for i in range(3)
            )

            ###

            tp = TextProperties()

            tp.set_text_color((*rgb, 1.))

            properties_map[rule_name] = tp

