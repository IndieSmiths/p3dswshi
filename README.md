# p3dswshi (Panda3D sushi) - simple interface for shader creation/experimentation

<!--
### TODO
### create and publish content about stand-in widgets, then add link to it here where it is missing
-->

`swshi` stands for **S**tand-in **W**idget **SH**ader **I**nterface and is also the Welsh word for sushi. I recommend reading this [brief essay on stand-in widgets]() to understand what they are and their purpose.

<!--
### TODO
### add screenshot here showing text, widgets and visualization on background of it all
-->

It is a simple Panda3D app that servers as a visual interface for creating and experimenting with shaders.


## Launching and navigating the app

It actually comes with an example you can run right away. To see it in action, launch the app by executing `python3 run.py` or `python3 -m p3dswshi` from the command line at the top of the repository (depending on your system, you might need to use `python` instead of `python3` and/or it may also be possible for you to just click the `run.py` file for the app to run.

Once you launch the app, it will present you:

1. text for a vertex shader and a fragment shader
2. various widgets tied to specific values on that text
3. a real-time visualization behind the text, demonstrating the shader in action

The widgets described in item 2 appear interleaved with lines of text, below the lines containing the value they are tied to.


## How to use the app

This app is small, but very flexible and powerful, not because of its code per se, but what it delivers. That is, since it is a fully-fledged Panda3D app/real-time environment, with all that it entails, you can edit the shader and underlying visualization as you like, which provides you with a playground to create and experiment with shaders.

The app as-is is meant as a demonstration on how to load the shader code, define which values are controlled by widgets and setup the visualization.

So how is it supposed to be used to serve as a playground for you? The answer is: it is meant to be copied elsewhere so you can edit it as you see fit. You can copy and paste the contents elsewhere on your disk or clone the repo and create branches to text your ideas, all the while using the original code as reference on how to do things.


## More

Created, published and maintained by [Kennedy Richard S. Guerra](https://kennedyrichard.com) with a public domain license [(The Unlicense)](https://unlicense.org).
