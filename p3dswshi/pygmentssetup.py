"""Setup for pygments and related objects/constants for general use."""

### standard library imports

from itertools import chain, takewhile

from string import ascii_letters, digits

from colorsys import rgb_to_yiq


### third-party imports

from pygments import highlight
from pygments.lexers.graphics import GLShaderLexer
from pygments.formatters import HtmlFormatter
from pygments.styles import get_all_styles, get_style_by_name



GLSL_LEXER = GLShaderLexer()
HTML_FORMATTER = HtmlFormatter(nowrap=True)
AVAILABLE_STYLES = tuple(get_all_styles())


def get_tokens_as_span_tags_per_line(glsl_code):
    return highlight(glsl_code, GLSL_LEXER, HTML_FORMATTER).splitlines()


def get_properties_map_for_given_style(style_name):

    properties_map = dict(

        _get_property_name_and_settings(line)

        for line in (

            HtmlFormatter(style=style_name)
            .get_style_defs()
            .splitlines()

        )

        if (

            line.startswith('.')
            and 'color:' in line
            and '/*' in line
            and '*/' in line

            # we are not interested in marking whitespace, so we exclude
            # the ".w " css rule;
            #
            # in fact, our custom solution for properly indenting
            # lines and parts of the line that start with whitespace
            # relies on such whitespace not being marked;
            #
            # this is so because when it is marked, the "\1" character is
            # put at the beginning of the line/part of the line and it is not
            # interpreted as whitespace, even though it is just a marker for
            # the text properties manager to know how to render that type of
            # text
            and not line.startswith('.w ')

        )

    )

    bg_color = _get_rgb_color(get_style_by_name(style_name).background_color)
    fg_color = _get_contrasting_color(bg_color)

    return (properties_map, fg_color, bg_color)


is_hex_char = frozenset(

    (
        *'abcdef',
        *'ABCDEF',
        *map(str, range(10)),
        
    )

).__contains__

is_letter_or_digit = frozenset(ascii_letters + digits).__contains__

def _get_property_name_and_settings(line):

    ### get rule name

    rule_name = ''.join(

        takewhile(is_letter_or_digit, line[1:])

    )

    ### get rgb color components
    rgb = _get_rgb_color(line)

    ###
    return (rule_name, {'color': rgb})

def _get_rgb_color(line):

    after_hash = line.index('#') + 1

    hex_chars = ''.join(

        takewhile(is_hex_char, line[after_hash:])

    )

    length = len(hex_chars)

    if length == 3:
        hex_chars = ''.join(chain(char * 2 for char in hex_chars))

    elif length != 6:

        raise ValueError(
            "Hex color after '#' must be comprised of"
            f" 3 or 6 characters, but {length} characters"
            " were found"
        )

    return tuple(

        int(
            hex_chars[i*2:i*2+2],
            16, # hex is base 16
        ) / 255

        for i in range(3)
    )


_get_luma = lambda color: rgb_to_yiq(*color)[0]

def _get_contrasting_color(color):
    """Return blackish or white-ish, whichever constrasts more.

    That is, whichever contrasts more with the given color.

    Parameters
    ==========
    color (tuple or list with floats representing rgb components)
    """
    ### if luma is greater than 50%, return blackish,
    ### otherwise return white-ish
    return (0.1, 0.1, 0.1) if _get_luma(color[:3]) > 0.5 else (0.9, 0.9, 0.9)
