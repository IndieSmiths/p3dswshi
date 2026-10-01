"""Facility for class to analyse and manage GLSL code info."""

### standard library import
from xml.etree.ElementTree import fromstring


### third-party imports

from pygments import highlight
from pygments.lexers.graphics import GLShaderLexer
from pygments.formatters import HtmlFormatter



GLSL_LEXER = GLShaderLexer()
HTML_FORMATTER = HtmlFormatter(nowrap=True)


class GLSLInfo:
    """Manages info on given glsl code for syntax highlighting and SWIs.

    SWI == stand-in widgets interface.
    """

    def __init__(self, glsl_code):

        span_tags_per_line = self.span_tags_per_line = (

            highlight(glsl_code, GLSL_LEXER, HTML_FORMATTER)
            .splitlines()

        )

        directives_map = self.directives_map = {

            line_index: directive

            for line_index, directive
            in _yield_directives(span_tags_per_line)

        }

        self.lines_info = (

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
                    [2:] # this removes the initial '//' chars
                    .lstrip()
                    [:SWSHI_DIRECTIVE_CHAR_NUM]
                    .lower()

                ) == 'swshi:'

            ):

                yield (
                    line_index,
                    span_tag.text[2:].strip().partition(':')[2].lstrip()
                )




UFS = 'unit float slider'
UFRB = 'unit float random button'
RGB = 'rgb'
RGBA = 'rgba'

def _yield_line_info(span_tags_per_line, directives_map):

    for line_index, content in enumerate(span_tags_per_line):

        if (directive := directives_map.get(line_index)):

            span_tags = fromstring(f'<line>{content}</line>')

            lower_directive = directive.lower()
            
            if lower_directive.startswith(UFS):

                standin_widget_name = UFS

                if lower_directive == UFS:
                    sw_kwargs = {}

                elif lower_directive.removeprefix(UFS)[0] == ';':

                    sw_kwargs = dict(

                        tuple(subitem.strip() for subitem in item.split('='))

                        for item in
                        lower_directive.removeprefix(UFS+';').split(',')

                    )

                else:
                    raise ValueError(f"Malformed directive: {directive!r}")

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_float(span_tags)
                )


            elif lower_directive == UFRB:

                standin_widget_name = UFRB
                sw_kwargs = {}

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_float(span_tags)
                )

            elif lower_directive == RGB:

                standin_widget_name = RGBA
                sw_kwargs = {'alpha': 'False'}

                ###

                text_slices, standin_slice_index = (
                    get_slices_and_index_for_03_commasep_floats(span_tags)
                )

            else:
                raise ValueError(f"Malformed directive: {directive!r}")

            yield (
                text_slices,
                standin_slice_index,
                standin_widget_name,
                sw_kwargs,
            )

        elif content:

            yield ''.join(

                get_highlighted_text(span_tag)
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


def get_slices_and_index_for_03_commasep_floats(span_tags):

    text_slices = []

    no_of_floats = 0
    accumulator = ''

    slice_index = 0

    for span_tag in span_tags:

        if no_of_floats == 3:
            accumulator += get_highlighted_text(span_tag)

        elif span_tag.attrib['class'] == 'mf':
            
            if no_of_floats == 0:

                if accumulator:

                    text_slices.append(accumulator)
                    accumulator = ''
                    slice_index += 1

                accumulator += get_highlighted_text(span_tag)

            elif no_of_floats == 1:
                accumulator += get_highlighted_text(span_tag)

            elif no_of_floats == 2:

                accumulator += get_highlighted_text(span_tag)
                text_slices.append(accumulator)
                accumulator = ''

            no_of_floats += 1

        elif no_of_floats in {1, 2}:

            class_name = span_tag.attrib['class']

            if class_name == 'w':
                pass

            elif class_name == 'p' and span_tag.text == ',':
                pass

            else:

                raise ValueError(
                    "There must only be whitespace and commas (',')"
                    f" between floats, but {class_name=} with {span_tag.text=}"
                    " was found"
                )

            accumulator += get_highlighted_text(span_tag)

        else:
            accumulator += get_highlighted_text(span_tag)

    if accumulator:
        text_slices.append(accumulator)

    if no_of_floats != 3:

        line_text = ''.join(span_tag.text for span_tag in span_tags)

        raise ValueError(
            "Didn't find 03 comma-separated floats in given string:"
            f" {line_text!r}"
        )

    return text_slices, slice_index


text_property_name_map ={
    'c1': 'single_comment',
    'mf': 'float',
}

def get_highlighted_text(span_tag):

    return (

        f'\1{tpn}\1{span_tag.text}\2'
        if (tpn := text_property_name_map.get(span_tag.attrib['class']))

        else span_tag.text

    )
