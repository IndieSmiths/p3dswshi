"""Facility for picking specific manager for give multiline datum."""

from .line import MultilineComment, SingleLine


def get_proper_manager(swshi, multilines_datum, scale):

    if isinstance(multilines_datum, str):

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

        if length == 4:

            return (

                SingleLine(
                    swshi=swshi,
                    parent=swshi.np,
                    line_info=multilines_datum,
                    scale=scale,
                )

            )

        elif length == 2:

            return (

                MultilineComment(
                    swshi=swshi,
                    parent=swshi.np,
                    lines_info=multilines_datum,
                    scale=scale,
                )

            )

        else:
            raise ValueError(f"Length must be 4 or 2, not {length}")
