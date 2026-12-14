"""Facility for class to analyse and manage GLSL code info."""

### standard library imports

from xml.etree.ElementTree import fromstring

from collections import deque

from ast import literal_eval

from re import search


### local imports

from ...p3dsetup import SYNTAX_COLORS_MANAGER

from ...pygmentssetup import get_tokens_as_span_tags_per_line



class GLSLInfo:
    """Manages info on given glsl code for syntax highlighting and SWIs.

    SWI == stand-in widgets interface.
    """

    def __init__(self, glsl_code):

        span_tags_per_line = self.span_tags_per_line = (
            get_tokens_as_span_tags_per_line(glsl_code)
        )

        self.max_lineno_digits = len(str(len(span_tags_per_line)))

        directives_map = self.directives_map = {

            line_index: directive

            for line_index, directive
            in _yield_simple_directives(span_tags_per_line)

        }

        range_span_tags_lines = _divide_in_ranges(span_tags_per_line)

        _expand_directives_if_needed(range_span_tags_lines, directives_map)

        self.multilines_data = (

            list(

                _yield_line_info(
                    range_span_tags_lines,
                    directives_map,
                )

            )

        )

SWSHI_DIRECTIVE_STARTER_STRING = 'swshi:'
SWSHI_DIRECTIVE_CHAR_NUM = len(SWSHI_DIRECTIVE_STARTER_STRING)

def _yield_simple_directives(span_tags_per_line):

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

                ) == SWSHI_DIRECTIVE_STARTER_STRING
            ):

                yield (
                    line_index,
                    span_tag.text[2:].strip().partition(':')[2].lstrip()
                )


def _divide_in_ranges(span_tags_per_line):

    index_line_pairs = deque(enumerate(span_tags_per_line))

    ranges_lines_pairs = []

    multilines = []
    current_multiline = []

    while index_line_pairs:

        index, content = index_line_pairs.popleft()

        span_tags = list(fromstring(f'<line>{content}</line>'))

        if not current_multiline:

            if (
                len(span_tags) == 1
                and span_tags[0].attrib['class'] == 'cm'
                and not span_tags[0].text.endswith('*/')
            ):
                current_multiline.append(index)

        elif not content:
            current_multiline.append(index)

        elif (
            len(span_tags) == 1
            and span_tags[0].attrib['class'] == 'cm'
        ):

            current_multiline.append(index)

            if span_tags[0].text.endswith('*/'):

                multilines.append(current_multiline.copy())
                current_multiline.clear()

        else:
            current_multiline.clear()

    ###

    if not multilines:

        return [

            (range(index, index+1), [line])

            for index, line in enumerate(span_tags_per_line)

        ]

    multiline_ranges = [

        range(multiline[0], multiline[-1]+1)
        for multiline in multilines

    ]

    index_line_map = dict(enumerate(span_tags_per_line))

    range_lines_pairs = []

    index_line_pairs = deque(enumerate(span_tags_per_line))

    while index_line_pairs:

        index, content = index_line_pairs.popleft()

        for multiline_range in multiline_ranges:

            if index in multiline_range:
                
                lines = [content] + [
                    index_line_pairs.popleft()[1]
                    for _ in range(len(multiline_range)-1)
                ]

                range_lines_pairs.append(
                    (
                        multiline_range,
                        lines,
                    )
                )

                break

        else:
            range_lines_pairs.append((range(index, index+1), [content]))

    return range_lines_pairs



SWSHI_DIRECTIVE_EXTRA_DEFS_STRING = 'swshi-extra-defs:'
SWSHI_DIRECTIVE_EXTRA_DEFS_CHAR_NUM = len(SWSHI_DIRECTIVE_EXTRA_DEFS_STRING)

def _expand_directives_if_needed(range_span_tags_lines, directives_map):

    multiline_comments = [

        [

            ''.join(

                span_tag.text
                for span_tag in fromstring(f'<line>{content}</line>')

            )

            for content in lines

        ]

        for range_obj, lines in range_span_tags_lines
        if len(range_obj) > 1

    ]

    ## map ids to index of respective directive

    swshi_id_to_index_map = {

        _get_extra_defs_id(directive_text): line_index

        for line_index, directive_text in directives_map.items()
        if 'extra-defs-id' in directive_text

    }

    ## reset directives on those indices

    for line_index in swshi_id_to_index_map.values():
        directives_map[line_index] = ''

    ## now fill the directives again with given extra definitions

    for first_line, *other_lines in multiline_comments:

        ### if first line doesn't contain extra-defs directive, skip

        after_comment_opener = first_line.index('/*') + 2

        if (

            first_line
            [after_comment_opener:] # only consider what's after comment opener
            .lstrip()
            [:SWSHI_DIRECTIVE_EXTRA_DEFS_CHAR_NUM]
            .lower()

        ) != SWSHI_DIRECTIVE_EXTRA_DEFS_STRING:

            continue


        ### otherwise, process extra arguments and expand directive data with
        ### them

        swshi_id = ''

        for line in other_lines:

            ## ignore (skip) empty lines and lines containing the substring
            ## the closes the comment ('*/')

            if (not line or '*/' in line.strip()):
                continue

            ## if line doesn't start with whitespace, it references a swshi_id

            elif line == line.lstrip():

                ### first, we clear the swshi id that might exist previously
                swshi_id = ''

                ### then we replace it by the contents of this line, but only
                ### if it is referenced in the swshi_id_to_index_map

                if (stripped_line := line.strip()) in swshi_id_to_index_map:
                    swshi_id = stripped_line

                ### if it is not reference in that map though, then the id
                ### is invalid (the user might have mistyped it); for now we
                ### print a message in order to let the user know

                else:
                    print(f"extra-defs-id not found: {stripped_line}")

            ## if we reach this elif scenario, then we have an indented
            ## non-empty line, which means its content is part of a swshi
            ## directive, so we append it to directive referenced by the
            ## swshi_id, that is, if we have a valid swshi_id

            elif swshi_id:

                index = swshi_id_to_index_map[swshi_id]
                directive_text = directives_map[index]

                contents = line.strip()

                if '=' in contents:

                    if (
                        not directive_text.rstrip().endswith(',')
                        and not directive_text.rstrip().endswith(';')
                    ):
                        contents = ',' + contents

                else:

                    if not directive_text.rstrip().endswith(';'):
                        contents = contents + ';'

                directives_map[index] += contents

ID_NAME_PATTERN = 'extra-defs-id=(.*)'

def _get_extra_defs_id(directive_text):
    return search(ID_NAME_PATTERN, directive_text).groups()[0].strip()


UFS = 'unit float slider'
RGB = 'rgb'
FE = 'float entry'
IE = 'int entry'

def _yield_line_info(range_span_tags_lines, directives_map):

    for range_obj, lines in range_span_tags_lines:

        if len(range_obj) > 1:

            yield (

                range_obj, 

                [

                    ''.join(

                        get_highlighted_text(span_tag)
                        for span_tag in fromstring(f'<line>{content}</line>')

                    )

                    for content in lines
                ],

            )

            continue

        line_index = range_obj[0]
        content = lines[0]

        if (directive := directives_map.get(line_index)) is not None:

            span_tags = fromstring(f'<line>{content}</line>')

            lower_directive = directive.lower()

            try:
            
                if lower_directive.startswith(UFS):

                    standin_widget_name = UFS

                    if lower_directive == UFS:
                        sw_kwargs = {}

                    elif lower_directive.removeprefix(UFS)[0] == ';':

                        sw_kwargs = dict(

                            tuple(
                                subitem.strip()
                                for subitem in item.split('=')
                            )

                            for item in
                            lower_directive.removeprefix(UFS+';').split(',')

                        )

                        if 'value_range' in sw_kwargs:

                            sw_kwargs['value_range'] = (
                                int(sw_kwargs['value_range'])
                            )

                    else:
                        raise ValueError(f"Malformed directive: {directive!r}")

                    ###

                    text_slices, standin_slice_index = (
                        get_slices_and_index_for_float(span_tags)
                    )


                elif lower_directive == RGB:

                    standin_widget_name = RGB
                    sw_kwargs = {}

                    ###

                    text_slices, standin_slice_index = (
                        get_slices_and_index_for_03_commasep_floats(span_tags)
                    )

                elif lower_directive.startswith(FE):

                    standin_widget_name = 'int float entry'

                    if lower_directive == FE:
                        sw_kwargs = {'type_name': 'floating'}

                    elif lower_directive.removeprefix(FE)[0] == ';':

                        sw_kwargs = dict(

                            tuple(
                                subitem.strip()
                                for subitem in item.split('=')
                            )

                            for item in

                            filter(

                                bool,

                                (
                                    lower_directive
                                    .removeprefix(FE+';').split(',')
                                ),

                            )

                        )

                        for param_name in (
                            'ndigits',
                            'min_value',
                            'max_value',
                            'normal_drag_increment',
                            'preciser_drag_increment',
                            'normal_click_increment',
                            'preciser_click_increment',
                        ):

                            if param_name in sw_kwargs:

                                sw_kwargs[param_name] = (
                                    literal_eval(sw_kwargs[param_name])
                                )

                        sw_kwargs['type_name'] = 'floating'

                    else:
                        raise ValueError(f"Malformed directive: {directive!r}")

                    ###

                    text_slices, standin_slice_index = (
                        get_slices_and_index_for_float(span_tags)
                    )

                elif lower_directive.startswith(IE):

                    standin_widget_name = 'int float entry'

                    if lower_directive == IE:
                        sw_kwargs = {'type_name': 'integer'}

                    elif lower_directive.removeprefix(IE)[0] == ';':

                        sw_kwargs = dict(

                            tuple(
                                subitem.strip()
                                for subitem in item.split('=')
                            )

                            for item in

                            filter(

                                bool,

                                (
                                    lower_directive
                                    .removeprefix(IE+';').split(',')
                                ),

                            )

                        )

                        for param_name in (
                            'ndigits',
                            'min_value',
                            'max_value',
                            'normal_drag_increment',
                            'preciser_drag_increment',
                            'normal_click_increment',
                            'preciser_click_increment',
                        ):

                            if param_name in sw_kwargs:

                                sw_kwargs[param_name] = (
                                    literal_eval(sw_kwargs[param_name])
                                )

                        sw_kwargs['type_name'] = 'integer'

                    else:
                        raise ValueError(f"Malformed directive: {directive!r}")

                    ###

                    text_slices, standin_slice_index = (
                        get_slices_and_index_for_integer(span_tags)
                    )

                else:
                    raise ValueError(f"Malformed directive: {directive!r}")

            except Exception as err:

                err_type_name = type(err).__name__
                err_str = str(err)

                yield (

                    line_index,

                    ''.join(

                        get_highlighted_text(span_tag)
                        for span_tag in fromstring(f'<line>{content}</line>')

                    ),

                    f"{err_type_name}: {err_str}",

                )

            else:

                yield (
                    line_index,
                    text_slices,
                    standin_slice_index,
                    standin_widget_name,
                    sw_kwargs,
                )

        elif content:

            yield (

                line_index,

                ''.join(

                    get_highlighted_text(span_tag)
                    for span_tag in fromstring(f'<line>{content}</line>')

                ),

            )

        else:
            yield line_index


def _is_float(span_tag):
    return span_tag.attrib['class'] == 'mf'

def get_slices_and_index_for_float(span_tags):

    text_slices = []

    got_float = False

    got_float = False
    accumulator = ''

    slice_index = 0

    possible_unary_op_tag = None

    for span_tag in span_tags:

        if possible_unary_op_tag is not None and not _is_float(span_tag):

            accumulator += get_highlighted_text(possible_unary_op_tag)
            possible_unary_op_tag = None

        ###

        if got_float:
            accumulator += get_highlighted_text(span_tag)

        elif span_tag.attrib['class'] == 'o' and span_tag.text in ('+', '-'):
            possible_unary_op_tag = span_tag

        elif _is_float(span_tag):

            if accumulator:

                text_slices.append(accumulator)
                accumulator = ''
                slice_index += 1

            got_float = True

            if possible_unary_op_tag is None:
                text_slices.append(get_highlighted_text(span_tag))

            else:

                text_slices.append(
                    get_highlighted_text(possible_unary_op_tag)
                    + get_highlighted_text(span_tag)
                )

                possible_unary_op_tag = None

        else:
            accumulator += get_highlighted_text(span_tag)


    if accumulator:
        text_slices.append(accumulator)

    if not got_float:

        line_text = ''.join(span_tag.text for span_tag in span_tags)
        raise ValueError(f"No float in given string: {line_text!r}")

    return text_slices, slice_index


def _is_int(span_tag):

    return (

        span_tag.attrib['class'] == 'mi'

        or (
            span_tag.attrib['class'] == 'mo'
            and span_tag.text == '0'
        )

    )

def get_slices_and_index_for_integer(span_tags):

    text_slices = []

    got_int = False

    got_int = False
    accumulator = ''

    slice_index = 0

    possible_unary_op_tag = None

    for span_tag in span_tags:

        if possible_unary_op_tag is not None and not _is_int(span_tag):

            accumulator += get_highlighted_text(possible_unary_op_tag)
            possible_unary_op_tag = None

        ###

        if got_int:
            accumulator += get_highlighted_text(span_tag)

        elif span_tag.attrib['class'] == 'o' and span_tag.text in ('+', '-'):
            possible_unary_op_tag = span_tag

        elif _is_int(span_tag):

            if accumulator:

                text_slices.append(accumulator)
                accumulator = ''
                slice_index += 1

            got_int = True

            if possible_unary_op_tag is None:
                text_slices.append(get_highlighted_text(span_tag))

            else:

                text_slices.append(
                    get_highlighted_text(possible_unary_op_tag)
                    + get_highlighted_text(span_tag)
                )

                possible_unary_op_tag = None

        else:
            accumulator += get_highlighted_text(span_tag)


    if accumulator:
        text_slices.append(accumulator)

    if not got_int:

        line_text = ''.join(span_tag.text for span_tag in span_tags)
        raise ValueError(f"No integer in given string: {line_text!r}")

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


def get_highlighted_text(span_tag):

    property_name = span_tag.attrib['class']

    if property_name == 'w':
        return span_tag.text

    return (

        f'\1{property_name}\1{span_tag.text}\2'
        if SYNTAX_COLORS_MANAGER.property_for_name_exists(property_name)

        else span_tag.text

    )

