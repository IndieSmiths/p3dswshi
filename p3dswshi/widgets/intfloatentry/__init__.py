"""Facility for entry widget to hold/edit integer or floating-point numbers."""

### standard library import
from functools import partial

### third-party imports
from 



TYPE_NAMES_TO_TYPE = {
    'integer': int,
    'floating': float,
}


NUM_TYPE_ENSURING_OPERATIONS = {
    int: round,
    float: float,
}


## identity function
return_untouched = lambda num: num

## empty function
empty_function = lambda: None


## custom formatter
RANGE_ERROR_FORMATTER = "{} argument must be of the following type: {}".format


class IntFloatEntry:

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        type_name='integer', # 'integer' or 'floating'
        min_value=None,
        max_value=None,
        normal_drag_increment=None,
        preciser_drag_increment=None,
        normal_click_increment=None,
        preciser_click_increment=None,

        name="int float entry",

    ):

        if type_name not in TYPE_NAMES_TO_TYPE:

            allowed_type_names = tuple(TYPE_NAMES_TO_TYPE)

            raise ValueError(
                f"'type_name' must be either of {allowed_type_names!r}"
            )

        self.type = TYPE_NAMES_TO_TYPE[type_name]

        self.ensure_num_type = NUM_TYPE_ENSURING_OPERATIONS[self.type]

        ###

        self.value = (

            self.type(

                SYNTAX_COLORS_MANAGER
                .remove_highlighting(self.glsl_line.get_slice_text())

            )

        )

        ###

        ### process the normal and precision drag increment arguments
        ### (they contain the amount to be added to the widget value
        ### depending on direction and amount of pixels travelled by
        ### the mouse cursor horizontally when the value
        ### incrementation/decrementation by mouse dragging is active

        ## provide default values for arguments if not provided

        if normal_drag_increment is None:
            normal_drag_increment = self.ensure_num_type(10)

        if preciser_drag_increment is None:
            preciser_drag_increment = self.ensure_num_type(1)

        ## check the arguments typing

        msg = (
            "{} must be of type hinted by the"
            " 'type_name' argument, which is"
            " one of the following: {}"
        )

        if type(normal_drag_increment) is not self.type:
            raise TypeError(msg.format("normal_drag_increment", self.type))

        if type(preciser_drag_increment) is not self.type:
            raise TypeError(msg.format("preciser_drag_increment", self.type))

        ## to guarantee the proper functioning of the feature, the arguments
        ## must always be positive

        msg = "{} must be positive."

        if normal_drag_increment < 0:
            raise ValueError(msg.format("normal_drag_increment"))

        if preciser_drag_increment < 0:
            raise ValueError(msg.format("preciser_drag_increment"))

        ## as an usability measure to guarantee the feature always works
        ## as intended, we decided to enforce ## the following rule:
        ## the normal drag increment must always be greater than or equal
        ## to the preciser increment

        if normal_drag_increment < preciser_drag_increment:

            raise ValueError(
                "normal_drag_increment must be >= preciser_drag_increment."
            )

        ## finally store them

        self.normal_drag_increment = normal_drag_increment
        self.preciser_drag_increment = preciser_drag_increment


        ### process the normal and precision click increment arguments
        ### (they contain the amount to be added to the widget value
        ### depending on the arrow button clicked)

        ## provide default values for arguments if not provided

        if normal_click_increment is None:
            normal_click_increment = self.ensure_num_type(10)

        if preciser_click_increment is None:
            preciser_click_increment = self.ensure_num_type(1)

        ## check the arguments typing

        msg = (
            "{} must be of type hinted by the 'type_name' argument,"
            " which is: {}"
        )

        if type(normal_click_increment) is not self.type:

            raise TypeError(
                msg.format("normal_click_increment", self.type)
            )

        if type(preciser_click_increment) is not self.type:

            raise TypeError(
                msg.format("preciser_click_increment", self.type)
            )

        ## to guarantee the proper functioning of the feature, the arguments
        ## must always be positive

        msg = "{} must be positive."

        if normal_click_increment < 0:
            raise ValueError(msg.format("normal_click_increment"))

        if preciser_click_increment < 0:
            raise ValueError(msg.format("preciser_click_increment"))

        ## as an usability measure to guarantee the feature always works
        ## as intended, we decided to enforce the following rule:
        ## the normal_click_increment must always be greater than or equal
        ## to the preciser increment

        if normal_click_increment < preciser_click_increment:

            raise ValueError(
                "normal_click_increment must be >= preciser_click_increment."
            )

        ## finally store them

        self.normal_click_increment = normal_click_increment
        self.preciser_click_increment = preciser_click_increment

        ### process range constraining arguments
        self.set_range(min_value, max_value)

        ###
        self.name = name

        ###
        self.build_visuals()

    def set_range(self, min_value, max_value):

        value = self.value

        ### process range constraining arguments

        range_is_constrained = (

            min_value is not None
            and max_value is not None

        )

        ## make extra checks/assignments depending on
        ## whether or not the range is constrained

        if range_is_constrained:

            ## ensure the maximum value is greater than or
            ## at least equal to the minimum value

            if not (max_value >= min_value):

                raise ValueError(
                    "arguments must follow rule: max_value >= min_value."
                )

            ## store values that will be needed for the
            ## update_image_like_range method

            # difference between maximum and minimum values
            self.difference = max_value - min_value

            # mininum value
            self.min_value = min_value

        ## define extra operation to update the widget's
        ## surface, depending on whether the widget's
        ## range is constrained or not

        self.range_like_image_update_operation = (

            self.update_image_like_range
            if range_is_constrained

            else empty_function

        )

        ## define minimum and maximum value clamping
        ## operations, according to whether the
        ## corresponding arguments are None or not;
        ##
        ## we also check whether the 'min_value' and
        ## 'max_value' arguments, when numeric, are of an
        ## allowed type;
        ##
        ## we also check whether the value is within the
        ## interval defined by the 'min_value'/'max_value'
        ## arguments, if applicable (that is, if the value
        ## is numeric, check whether it complies with
        ## the 'min_value'/'max_value' arguments which
        ## are numeric too;

        # if min_value is not None, that is, if it is numeric, check wheter
        # it is of an allowed type and perform additional setups

        if min_value is not None:

            ## if given minimum value is not one of the expected type
            ## a ValueError must be raised to indicate this forbidden
            ## scenario

            if type(min_value) is not self.type:

                raise ValueError(
                    RANGE_ERROR_FORMATTER("min_value", self.type)
                )

            ## otherwise, we store a partial of the max
            ## function with the minimum value as the
            ## clamping operation;
            ##
            ## note: remember that to clamp to a
            ## minimum value, we should use max since
            ## we want min_value to have preference
            ## over values below it; it's how a
            ## minimum value is supposed to work;
            ##
            ## we also check whether the value, if numeric,
            ## complies with the defined boundary

            else:

                ## store clamping operation
                self.clamp_min = partial(max, min_value)

                ## if the value is numeric, but it is
                ## below the minimum value allowed,
                ## raise an error explaining the problem

                if value is not None and value < min_value:

                    msg = (
                        (
                            "value must be None or "
                            if self.allow_none
                            else "value must be "
                        )
                        + ">= "
                        + str(min_value)
                    )

                    raise ValueError(msg)

        # if min_value is None, though, it means no minimum
        # value clamping must take place, so we set a
        # dummy clamping operation, one which returns the
        # value as-is, without changing it
        else:
            self.clamp_min = return_untouched

        # if max_value is not None, that is, if it is
        # numeric, check wheter it is of an allowed type
        # and perform additional setups

        if max_value is not None:

            ## if given maximum value is not one of the expected type
            ## a ValueError must be raised to indicate this forbidden
            ## scenario

            if type(max_value) is not self.type:

                raise ValueError(
                    RANGE_ERROR_FORMATTER("max_value", self.type)
                )

            ## otherwise, we store a partial of the min
            ## function with the maximum value as the
            ## clamping operation;
            ##
            ## note: remember that to clamp to a
            ## maximum value, we should use min since
            ## we want max_value to have preference
            ## over values above it; it's how a
            ## maximum value is supposed to work;
            ##
            ## we also check whether the value, if numeric,
            ## complies with the defined boundary

            else:

                ## store clamping operation
                self.clamp_max = partial(min, max_value)

                ## if the value is numeric, but it is
                ## above the maximum value allowed,
                ## raise an error explaining the problem

                if value is not None and value > max_value:

                    msg = (
                        (
                            "value must be None or "
                            if self.allow_none
                            else "value must be "
                        )
                        + "<= "
                        + str(max_value)
                    )

                    raise ValueError(msg)

        # if max_value is None, though, it means no maximum
        # value clamping must take place, so we set a
        # dummy clamping operation, one which returns the
        # value as-is, without changing it
        else:
            self.clamp_max = return_untouched

    def update_image_like_range(self):
        """Draw colored background with width proportional to value.

        That is, proportional to how much of the possible range the value
        represents, i. e., the percentage.

        For instance, if min_value
        """

    def build_visuals(self):
