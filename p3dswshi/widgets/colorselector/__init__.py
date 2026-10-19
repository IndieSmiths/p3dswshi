"""Facility for widget to pick color."""

### standard library import
from colorsys import rgb_to_hls, hls_to_rgb

### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker, TextNode


### local imports

from ...p3dsetup import (
    base,
    get_mouse_pos,
    FIXED_WIDTH_FONT,
    SYNTAX_COLORS_MANAGER,
)

from ...pixel2dutils.nodepathpositioning import NodePath2DPosManager

from .sliders import (
    hue_slider_maker,
    lightness_slider_maker,
    saturation_slider_maker,
)



### module level objects/constants

## needle card: used to generate needles that serve as indicators of
## color value within sliders (they follow the mouse the user drags the
## mouse over one of the sliders)

_needle_card = CardMaker("needle")

_needle_card.setColor(.0, .0, .0, .1)
_needle_card.setFrame(0, 3, -20, 0)



### class definition

class ColorSelector:

    def __init__(

        self,

        # glsl context
        glsl_line,

        # widget settings

        alpha=False,
        name='color selector',

    ):
        """Perform setups, store settings.

        Parameters
        ==========

        glsl_line (instance of SingleLine)

            contains data regarding line of GLSL code related to this widget;
            more precisely, the excerpt of that line that this widget stands in
            for.

        alpha (bool)
            if True, includes elements to control the alpha component.

        name (str)
            optional name for the widget; if not given, a default text is used
            instead.
        """
        self.glsl_line = glsl_line
        self.alpha = alpha
        self.name = name

        self.active_component = None

        self.value = self.glsl_line.get_value()

        rgb = self.get_floats_from_value()

        self.value_map = {

            component_key: value

            for component_key, value in zip(

                (
                    'red',
                    'green',
                    'blue',
                ),

                rgb,
            )

        }

        hls = rgb_to_hls(*rgb)

        self.value_map.update(

            (component_key, value)

            for component_key, value in zip(

                (
                    'hue',
                    'lightness',
                    'saturation',
                ),

                rgb,
            )

        )

        self.build_visuals()

    def build_visuals(self):

        np = self.np = (
            self
            .glsl_line
            .widgets_np
            .attachNewNode("color selector")
        )

        self.pms = pms = []

        title_text = self.name if self.name else "color selector"

        title = (

            OnscreenText(
                parent=np,
                text=title_text,
                font=FIXED_WIDTH_FONT,
                scale=20,
                pos=(0, -0), # bottomleft
                fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                align=TextNode.ALeft,
                mayChange=False,
            )

        )

        title_pm = NodePath2DPosManager(title)

        pms.append(title_pm)

        ###

        smap = self.slider_map = {}
        nmap = self.needle_map = {}
        omap = self.osct_map = {}

        left, top = (
            title_pm.left,
            title_pm.bottom - 10,
        )

        for component_key, slider_maker in (

            ('hue', hue_slider_maker),
            ('lightness', lightness_slider_maker),
            ('saturation', saturation_slider_maker),

        ):

            slider = slider_maker.attach_new_node_to_parent(np)
            needle = np.attachNewNode(_needle_card.generate())

            value_osct = (

                OnscreenText(
                    parent=np,
                    text="0.000",
                    font=FIXED_WIDTH_FONT,
                    scale=20,
                    pos=(0, -0), # bottomleft
                    fg=(*SYNTAX_COLORS_MANAGER.fg_color, 1.),
                    align=TextNode.ALeft,
                    mayChange=True,
                )

            )

            slider_pm = NodePath2DPosManager(slider)
            needle_pm = NodePath2DPosManager(needle)
            value_osct_pm = NodePath2DPosManager(value_osct)

            smap[component_key] = (slider, slider_pm)
            nmap[component_key] = (needle, needle_pm)
            omap[component_key] = (value_osct, value_osct_pm)

            slider_pm.topleft = (left, top)
            needle_pm.midbottom = slider_pm.center

            value_osct_pm.midleft = (
                slider_pm.right + 10,
                slider_pm.centery,
            )

            pms.extend((slider_pm, needle_pm, value_osct_pm))

            left, top = (
                slider_pm.left,
                slider_pm.bottom - 10,
            )

        ###
        self.update_all_sliders_with_value()

        ###
        self.pm = NodePath2DPosManager(self.np)

    def on_mouse_click(self, mouse_pos):
        
        mouse_x, mouse_y = mouse_pos

        for component_key, (slider, slider_pm) in self.slider_map.items():

            if slider_pm.collidepoint(mouse_x, mouse_y):

                self.active_component = component_key

                self.update_component_value(component_key, slider_pm, mouse_x)

                base.taskMgr.add(
                    self.watch_mouse_on_slider,
                    "Watch mouse on slider (color selector)"
                )

    def watch_mouse_on_slider(self, task):

        ### if mouse is out of screen, task is done
        ###
        ### we just set the active_component as None before being done with the
        ### task

        if (mouse_pos := get_mouse_pos()) is None:

            self.active_component = None
            return task.done

        ### if there's no active component, task is done
        if self.active_component is None:
            return task.done

        ### if mouse does not collide with the slider, the task is done
        ###
        ### we just set the active_component as None before being done with the
        ### task

        slider, slider_pm = self.slider_map[self.active_component]

        if not slider_pm.collidepoint(*mouse_pos):

            self.activate_component = None
            return task.done

        ### otherwise, we update the value based on mouse position
        ### and the task goes on

        self.update_component_value(
            self.active_component,
            slider_pm,
            mouse_pos[0]
        )

        return task.cont

    def update_component_value(self, cpkey, slider_pm, mouse_x):

        left_boundary = slider_pm.left + 21
        right_boundary = slider_pm.right - 21

        _, needle_pm = self.needle_map[cpkey] 

        if mouse_x <= left_boundary:

            value = 0.

            needle_pm.midbottom = (
                left_boundary,
                slider_pm.centery,
            )

        elif mouse_x >= right_boundary:

            value = 1.

            needle_pm.midbottom = (
                right_boundary,
                slider_pm.centery,
            )

        else:

            value = (mouse_x - left_boundary) / 360

            needle_pm.midbottom = (
                mouse_x,
                slider_pm.centery,
            )


        if value != self.value_map[cpkey]:

            self.value_map[cpkey] = value
            self.osct_map[cpkey][0].setText(str(round(value, 3)))
            self.update_stored_value()

    def on_mouse_release(self, mouse_pos):
        self.active_component = None

    def update_all_sliders_with_value(self):

        h, l, s = rgb_to_hls(*self.get_floats_from_value())

        smap = self.slider_map
        nmap = self.needle_map
        omap = self.osct_map

        for component_key, value in (
            ('hue', h),
            ('lightness', l),
            ('saturation', s),
        ):

            slider_pm = smap[component_key][1]
            needle_pm = nmap[component_key][1]

            left_boundary = slider_pm.left + 21

            offset = round(value * 360)

            x = left_boundary + offset

            needle_pm.midbottom = (
                x,
                slider_pm.centery,
            )

            omap[component_key][0].setText(str(round(value, 3)))

    def get_floats_from_value(self):

        return (

            tuple(

                map(
                    float,

                    (
                        SYNTAX_COLORS_MANAGER.remove_highlighting(self.value)
                    ).split(', ')
                )

            )

        )

    def update_stored_value(self):

        vmap = self.value_map

        hls = tuple(
            vmap[cpkey]
            for cpkey in ('hue', 'lightness', 'saturation')
        )

        rgb = hls_to_rgb(*hls)

        self.value = ', '.join(

            map(

                SYNTAX_COLORS_MANAGER.wrap_float,

                map(

                    str,

                    (
                        round(i, 3)
                        for i in rgb
                    ),

                ),

            )

        )

        self.glsl_line.set_value(self.value)
