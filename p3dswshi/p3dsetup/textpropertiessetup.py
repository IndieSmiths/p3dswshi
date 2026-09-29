"""Facility with function to setup text properties."""

from panda3d.core import (
    TextPropertiesManager,
    TextProperties,
)


def _setup_text_properties():

    tpmgr_pt = TextPropertiesManager.getGlobalPtr()
    
    for property_name, method_values_pairs in (

        (

            'single_comment',

            (
                ('set_text_color', (0.3, 1., 0.3, 1.)),
            )

        ),

        (

            'float',

            (
                ('set_text_color', (1., 0.3, 0.3, 1.)),
            )

        ),

    ):

        tp = TextProperties()

        for method_name, values in method_values_pairs:
            getattr(tp, method_name)(*values)

        tpmgr_pt.setProperties(property_name, tp)
