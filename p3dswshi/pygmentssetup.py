"""Setup for pygments and related objects/constants for general use."""

### third-party imports

from pygments import highlight
from pygments.lexers.graphics import GLShaderLexer
from pygments.formatters import HtmlFormatter
from pygments.styles import get_all_styles



GLSL_LEXER = GLShaderLexer()
HTML_FORMATTER = HtmlFormatter(nowrap=True)
AVAILABLE_STYLES = tuple(get_all_styles())


def get_tokens_as_span_tags_per_line(glsl_code):
    return highlight(glsl_code, GLSL_LEXER, HTML_FORMATTER).splitlines()

def get_css_rules_for_given_style(style_name):

    return (

        line

        for line
        in HtmlFormatter(style=style_name).get_style_defs().splitlines()

        if (
            line.startswith('.')
            and 'color:' in line
            and '/*' in line
            and '*/' in line
        )

    )
