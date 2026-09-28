"""Facility for class to analyse and manage GLSL code info."""

### standard library import
from xml.etree.ElementTree import fromstring


### third-party imports

from pygments import highlight
from pygments.lexers.graphics import GLShaderLexer
from pygments.formatters import HtmlFormatter



GLSL_LEXER = GLShaderLexer
HTML_FORMATTER = HtmlFormatter(nowrap=True)


class GLSLInfo:
    """Manages info on given glsl code for syntax highlighting and SWIs.

    SWI == stand-in widgets interface.
    """

    def __init__(self, glsl_code):

        span_tags_per_line = (

            highlight(shader_text, GLSL_LEXER, HTML_FORMATTER)
            .splitlines()

        )

        directives_map = {

            line_index: directive

            for line_index, directive
            in _yield_directives(span_tags_per_line)

        }

        lines_info = (

            list(

                _yield_line_info(
                    span_tags_per_line,
                    directives_map,
                )

            )

        )

SWSHI_DIRECTIVE_CHAR_NUM = len('swshi:')

def _yield_directives(span_tags_per_line):

    for line_index, content in enumerate(span_tags_per_line):

        if not content: continue

        for span_tag in fromstring(f'<line>{content}</line>'):

            if (

                span_tag.attrib['class'] == 'c1'

                and (

                    span_tag
                    .text
                    .lstrip()
                    [:SWSHI_DIRECTIVE_CHAR_NUM+1]
                    .lower()

                ) == 'swshi:'

            ):

                yield (
                    line_index,
                    span_tag.text.strip()[INDEX_AFTER_SWSHI:].lstrip()
                )



SWSHIInfo = (
    namedtuple(
        'SWSHIInfo',
        'text_slices standin_slice_index swi_name swi_kwargs'
    )
)

UFS = 'unit float slider'
UFRB = 'unit float random button'
RGB = 'rgb'

def _yield_line_info(span_tags_per_line, directives_map):

    for line_index, content in enumerate(span_tags_per_line):

        if (directive := directives_map.get(line_index)):

            span_tags = fromstring(f'<line>{content}</line>')

            lower_directive = directice.lower()
            
            if lower_directive.startswith(UFS):

                standin_widget_name = UFS

                if lower_directive == UFS:
                    kwargs = {}

                elif lower_directive.removeprefix(UFS)[0] == ';':

                    kwargs = dict(

                        tuple(subitem.strip() for subitem in item.split('='))

                        for item in
                        lower_directive.removeprefix(UFS+';').split(',')

                    )

                else:
                    raise ValueError(f"Malformed directive: {directive}")

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_float(span_tags)
                )


            elif lower_directive == UFRB:

                standin_widget_name = UFRB
                kwargs = {}

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_float(span_tags)
                )

            elif lower_directive == RGB:

                standin_widget_name = RGBA
                kwargs = {'alpha': 'False'}

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_03_commasep_floats(span_tags)
                )

        elif content:

            yield ''.join(
                
                get_highlighted_text(span_tag.text)
                for span_tag in fromstring(f'<line>{content}</line>')

            )

        else:
            yield content


def get_slices_and_index_for_float(span_tags):

    text_slices = []

    got_float = False

    got_float = False
    accumulator = ''

    slice_index = 0

    for span_tag in span_tags:

        if got_float:
            accumulator += get_highlighted_text(span_tag)

        elif span_tag.attrib['class'] == 'mf':

            if accumulator:

                text_slices.append(accumulator)
                accumulator = ''
                slice_index += 1

            got_float = True

            text_slices.append(get_highlighted_text(span_tag))

        else:
            accumulator += get_highlighted_text(span_tag)

    if accumulator:
        text_slices.append(accumulator)

    if not got_float:

        line_text = ''.join(span_tag.text for span_tag in span_tags)
        raise ValueError(f"No float in given string: {line_text!r}")

    return text_slices, slice_index


def get_slices_and_index_for_03_commasep_floats

    text_slices = []

    floats = 0
    accumulator = ''

    slice_index = 0

    for span_tag in span_tags:

        if floats == 3:
            accumulator += get_highlighted_text(span_tag)

        elif span_tag.attrib['class'] == 'mf':
            
            if floats == 0:

                if accumulator:

                    text_slices.append(accumulator)
                    accumulator = ''
                    slice_index += 1

            elif floats == 2:

                accumulator += get_highlighted_text(span_tag)
                text_slices.append(accumulator)
                accumulator = ''

            else:

                floats += 1
                accumulator += get_highlighted_text(span_tag)

        elif floats in {1, 2}:
            accumulator += get_highlighted_text(span_tag)

        else:
            accumulator += get_highlighted_text(span_tag)

    if accumulator:
        text_slices.append(accumulator)

    if floats != 3:

        line_text = ''.join(span_tag.text for span_tag in span_tags)

        raise ValueError(
            "Didn't find 03 comma-separated floats in given string:"
            f" {line_text!r}"
        )

    return text_slices, slice_index

text_property_name_map ={
    'c1': 'comment',
    'mf': 'float',
}

def get_highlighted_text(span_tag):

    return (

        f'\1{tpr}\1{span_tag.text}\2'
        if (tpr := text_property_name_map.get(span_tag.attrib['class'])):

        else span_tag.text

    )
