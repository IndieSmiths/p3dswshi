"""Facility for picking specific manager for given multiline datum."""

from .line import MultilineComment, SingleLine



def get_proper_manager(swshi, multilines_datum, scale):

    if isinstance(multilines_datum, int): # empty line

        return (

            SingleLine(
                swshi=swshi,
                parent=swshi.np,
                line_info=multilines_datum,
                scale=scale,
            )

        )

    else:

        length = len(multilines_datum)

        ## single line with stand-in widget

        if length == 5:

            return (

                SingleLine(
                    swshi=swshi,
                    parent=swshi.np,
                    line_info=multilines_datum,
                    scale=scale,
                )

            )

        elif length == 2:

            ## regular single line

            if isinstance(multilines_datum[1], str):

                return (

                    SingleLine(
                        swshi=swshi,
                        parent=swshi.np,
                        line_info=multilines_datum,
                        scale=scale,
                    )

                )

            ## multiline comment

            else:

                return (

                    MultilineComment(
                        swshi=swshi,
                        parent=swshi.np,
                        lines_info=multilines_datum,
                        scale=scale,
                    )

                )

        ## single line with a malformed swshi directive
        ## (if any are found)

        elif length == 3:

            return (

                SingleLine(
                    swshi=swshi,
                    parent=swshi.np,
                    line_info=multilines_datum,
                    scale=scale,
                )

            )

        else:
            raise ValueError(f"Length must be 5 or 2, not {length}")
