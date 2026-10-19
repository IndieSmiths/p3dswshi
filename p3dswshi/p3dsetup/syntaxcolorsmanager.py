"""Facility with manager for text properties used for syntax highlighting."""

### third-party imports

from panda3d.core import (
    TextPropertiesManager,
    TextProperties,
)


### local imports

from ..pygmentssetup import (
    AVAILABLE_STYLES,
    get_properties_map_for_given_style,
)




STYLE_TO_PROPERTIES_MAP = {}
STYLE_TO_FG_MAP = {}
STYLE_TO_BG_MAP = {}


class SyntaxColorsManager():

    def __init__(self, bg_color_setter):

        self.set_background_color = bg_color_setter

        self.style = ''

        tpmgr_ptr = TextPropertiesManager.getGlobalPtr()

        self.set_properties = tpmgr_ptr.setProperties
        self.clear_properties = tpmgr_ptr.clearProperties
        self.property_for_name_exists = tpmgr_ptr.hasProperties

    def set_style(self, style_name):

        if style_name not in AVAILABLE_STYLES:
            return

        if self.style:
            self.remove_properties_for_current_style()

        self.style = style_name
        self.set_properties_for_current_style()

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

        ###

        self.fg_color = STYLE_TO_FG_MAP[self.style]
        self.bg_color = STYLE_TO_BG_MAP[self.style]

        self.set_background_color(*self.bg_color)

    def create_properties_for_current_style(self):

        properties_map = STYLE_TO_PROPERTIES_MAP[self.style] = {}

        property_name_to_text_settings, fg_color, bg_color = (
            get_properties_map_for_given_style(self.style)
        )

        ## create and store properties

        for (
            property_name, text_settings
        ) in property_name_to_text_settings.items():

            tp = TextProperties()

            rgb = text_settings['color']

            tp.set_text_color((*rgb, 1.))

            properties_map[property_name] = tp

        ## store fg and bg colors

        STYLE_TO_FG_MAP[self.style] = fg_color
        STYLE_TO_BG_MAP[self.style] = bg_color

    def wrap_float(self, text):
        return f"\1mf\1{text}\2"


    @staticmethod
    def remove_highlighting(text):

        text = text.replace('\2', '')

        while '\1' in text:

            istart = text.index('\1')
            iend = text.index('\1', istart+1)

            text = text[:istart] + text[iend+1:]

        return text
