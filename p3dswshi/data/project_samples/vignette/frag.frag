/*
This vignette shader used as the default example for p3dswshi
was taken from totex at https://github.com/totex/Panda3D-shaders
and adapted for use here.

It is a very minimalist example and no license was provided by the
author, so I intend to replace it in the future by a more complex
shader for learning purposes.

Namely, I'd like to find a shader whose values can be used to instantiate
at least one of each available stand-in widget (including the ones to be
created in the future), so that users can use it as a comprehensive
demonstration of all available widgets and how to pick them.
*/

#version 330

uniform vec2 resolution;

out vec4 outColor;

const float outerRadius = 0.65; // swshi: unit float slider
const float innerRadius = 0.3; // swshi: unit float slider; value_range=300
const float intensity = 0.6; // swshi: extra-defs-id=my_float_entry


void main() {

    vec4 color = vec4(1.0, 1.0, 1.0, 1.0); // swshi: rgb
    vec2 relativePosition = gl_FragCoord.xy / resolution - 0.5;
    float len = length(relativePosition);
    float vignette = smoothstep(outerRadius, innerRadius, len);
    color.rgb = mix(color.rgb, color.rgb * vignette, intensity);

    outColor = color;
}

/* swshi-extra-defs:

my_float_entry

    float entry

        ndigits=2,
        min_value=.0,
        max_value=1.,
        normal_drag_increment=.1,
        preciser_drag_increment=.01,
        normal_click_increment=.1,
        preciser_click_increment=.01,

*/
