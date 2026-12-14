# p3dswshi (Panda3D sushi) - Edit/visualize GLSL code/shaders in Panda3D via custom widgets (GUIFT interface)

Panda3D sushi (p3dswshi) is a desktop Panda3D app that servers as a visual interface for assisting in the development, edition and experimentation of GLSL shaders. It allows users to see and edit GLSL code using widgets, as well as visualize the corresponding shaders running in real time.

<p align="center">
<img alt="Animated GIF showing usage of p3dswshi app (more specifically, the unit float slider widgets)." src="https://i.imgur.com/OYR8qf9.gif" />
</p>

<p align="center">
<img alt="Animated GIF showing usage of p3dswshi app (more specifically, the int float entry widget)." src="https://i.imgur.com/74yCmMf.gif" />
</p>

<p align="center">
<img alt="Animated GIF showing usage of p3dswshi app (more specifically, the color selector widget)." src="https://i.imgur.com/0nrVrsJ.gif" />
</p>

Although the GIFs above show a very simple interface to visualize/edit a relatively simple vignette shader, the swshi app can be used to edit/visualize shaders of any complexity, as long as the shader can be handled by Panda3D. To visualize and edit their shaders, users provide their shader code and edit a small template script in order to customize the visualization (for instance, optionally providing a 3D model to load instead of using a plane, etc.).

> [!IMPORTANT]
> GenAI/LLMs were **not** used in the making of this app. All code/visuals/writing were made by the author or other people.
> 
> If you think genAI/LLMs are appropriate/good tools for software development, the creator/maintainer respects your opinion and kindly invites you to fork the project and develop your own version to your liking. It was released with perhaps the most permissive public domain license there is. Just please, make sure to use a different visual identity and name in order not to confuse people.

`p3d` (p-three-d) stands for **Panda3D** and `swshi` (sushi) stands for **S**tand-in **W**idget **SH**ader **I**nterface (swshi is also the Welsh word for sushi). It uses a GUI approach called **GUIFT** or **Stand-in Widgets**, which is presented/proposed in [this essay](https://kennedyrichard.com/essays/new-gui-approach-guift-stand-in-widgets.html). Please, consider reading that essay in order to understand what they are and their purpose.

p3dswshi is made with pure Python on top of the [panda3d][] framework (and a bit of the excellent [Pygments][] library as well), by [Kennedy Richard Silva Guerra][] (born in 1990), as part of the [Indie Smiths][] project (which is really just a fancy name for the collection of his open-source projects).

> [!IMPORTANT]
> The app is already fully functional, but in beta pre-release (v1.0.0 beta). Regardless, the API is not expected to change significantly anymore, that is, it is only expected to be incremented/improved in backward-compatible ways, mostly by adding new useful widgets as needed. Check the **Roadmap** section of this document for a bit more info.


## How to use the app


### loading your code/visualization

Once you launch the app (you can see how in the **installing/launching** section of this README document), a sample project is loaded by default so users can play with it to try the app. Press the "Save as..." button at the top left corner of the screen and save a copy of the project in another folder. If you want you can create a new folder at the location where you want to save a copy of the project within the file browser panel that shows, using the button highlighted on the image below:

<p align="center">
<img alt="Image showing the top of the file browser within swshi, with the button to create a new folder highlighted." src="https://i.imgur.com/YQqz5jU.png" />
</p>

Once you selected the folder wherein you want to save a copy of the project within the file browser and confirm by pressing the "Ok" button, a new copy of the project will be save at the selected folder and loaded right away on the app.

At this point you can look into that folder with the file browser/explorer of your system. This is what you'll find:

- a **.vert or **.vert.glsl** file containing the GLSL vertex shader code
- a **.frag or **.frag.glsl** file containing the GLSL fragment shader code
- a **vizmanager.py** script containing a **VizManager** class used to set up the shader visualization

Now if you want you can replace the GLSL files by the GLSL files for your own shader. You can also edit the Python script to customize the visualization. Perhaps instead of a plane you want to load a model instead. Just include any extra file you need into that folder (perhaps nested in other folders if you wish) and edit the script as you see fit. The script itself has plenty of comments instructing people on who to use/edit it (in fact, the vast majority of the file is comprised of comments or documentation strings, since it is possible to achieve a lot with very little code).

The Python script must be named `vizmanager.py` and have a class named `VizManager`, but the shader files can have any name, as long as they have proper extensions (either `.vert`/`.vert.glsl` for the vertex shader and either `.frag`/`.frag.glsl` for the fragment shader).

Once you replace the files/edited the script, if the app windows is still open, you can hit the `Reload` button and your shader code and respective visualization will appear on the app. If the app was closed, just launch it and load your project by hitting the `Open` button and selecting the folder containing your files in the file browser.

However, once everything loads, you might notice the GLSL code shown in the app has no widgets to edit their values. That's because you need to tell p3dswshi which parts of your GLSL code you want to control via widgets. It can actually be as simple as adding a comment like the one below in the line where you want to put your widget:

```glsl
const float outerRadius = 0.65; // swshi: unit float slider
```

![Default slider in action](https://i.imgur.com/qEIqqpG.gif)

That is, you are requesting `swshi` to put a unit float slider widget on that line (the widget will stand-in for the first float or double found on that line and will allow you to drag it to edit the value in the range `0.0 <= value <= 1.0`).

The next section will show you all the needed details to pick the available widgets and define extra configurations for them.


### telling p3dswshi which widgets to use

You tell p3dswshi which widgets to use by adding comments on the GLSL code indicating where to put the widgets and optionally providing extra configurations to customize the widgets themselves.

In fact, you can see some of such comments on the GIFs showing the app at the top of this document (but because the quality of the GIFs is poor in order to keep their size manageable, I'll show such comments here, along with more complete information that is not shown on the GIFs).

In summary, you append a `// swshi:` comment to the line containing the value or set of values your widget will stand in for, followed by instructions that will tell the app which widget to use and optional additional configurations.

Additionally, for more complex widgets there can be a lot of extra configuration, which would result in a very large comment, so there's also a way to simply mark a line where you want to put the widget with a short comment and provide the extra configurations in a multiline comment later in the file (we recommend putting it either right after the line with the respective short comment or at the very end of the file).

The next subsections will explain all of it.


#### unit float slider

For instance, to add a slider widget that handles floating values in the range `0.0 <= value <= 1.0`, you simply add a comment to a line containing a GLSL float/double. The comment simply communicates the name of the widget after the `// swshi:` part, which is `unit float slider`:

```glsl
const float outerRadius = 0.65; // swshi: unit float slider
```

![Unit float slider in action](https://i.imgur.com/qEIqqpG.gif)

The first float/double found on that line will be controlled by a unit float slider.

Additionally, after the name of the widget, you can pass comma-separated `key=value` pairs describing extra configuration for the widget:

```glsl
const float innerRadius = 0.3; // swshi: unit float slider; value_range=300
```

![Unit float slider in action, with a value range configuration](https://i.imgur.com/YkSJ5Ea.gif)

The comment on the line shown above requests the value range of the widget to be 300, instead of the default one. This means the draggable area of the slide will be 300 pixels wide, providing a higher precision of the values provided in that `0.0 <= value <= 1.0` range.

In addition to `value_range`, unit float sliders also have a `ndigits` configuration, which works exactly like the `ndigits` parameter in Python's built-in function round().

Although we don't have a slider widget to pick from a range of integers yet, but they should be implemented in the next round of development (more precisely, the underlying class will be extend to handle both float/double and integers, but users don't need to worry about such details because the exposed API already provides all configurations needed).

However, even though we don't have such integers slider yet, because the GUIFT/stand-in widgets approach that the app uses is very versatile, you can already achieve this with some creativity:

```glsl
float progress_along_range = 0.3; // swshi: unit float slider

int integer_from_0_to_100 = round(progress_along_range * 100);

/*

if you wanted, you could have also incremented/decremented the integer
to alter the range:

int integer_from_20_to_120 = round(progress_along_range * 100) + 20;

*/
```

Even so, a dedicated slider for integers should be made available as soon as possible.


#### int float entry

An int float entry is an entry widget that replaces either integers or float/double numbers.

To request an entry for editing integers, use `int entry` as the name of the widget:

```glsl
const int amount = 10; // swshi: int entry
```

![Entry for editing integers](https://i.imgur.com/oK57LQ7.gif)

To request an entry for editing floats/doubles, use `float entry` as the name of the widget.

```glsl
const float intensity = 0.6; // swshi: float entry
```

![Entry for editing float/double numbers](https://i.imgur.com/9aV40tu.gif)

Int float entries are very versatile entry widgets that allow one to:

1. type in values
1. type in some expressions
1. click and drag the widget to change the value (optionally holding the shift key for extra precision)
1. click the buttons on its sides in order to decrement or increment the value
1. define lower and upper boundaries for the value it holds (minimum and maximum)

If (and only if) you define lower and upper boundaries, the background of the area that holds the value turns into a progressbar-like indicator, showing how far along the allowed range the value is.

In an earlier version of the app, there's was a different widget called "unit float random button" which as the name implies was just a button to generate a random float value in the range `0.0 <= value <= 1.0`. Its purpose was to help people experiment with random values (sometimes trying things at random can produce surprisingly useful/relevant results). However, it was removed because soon it will be added as part of the int float entry, generating random integers and floating numbers. This way users will have access to the best of both worlds: randomness by clicking the "random button" and precision by either typing in a desired value, dragging the mouse over the widget or clicking the buttons on the entry's sides.

> [!IMPORTANT]
> The paragraphs below teach an alternative way to pick a widget and custom configurations for them, which applies to all widgets (it is specially useful when the widget has many configurations, to avoid creating a very long comment in the line where you want to put your widget)

Since int float entries have so many capabilities with their respective configurations, comments requesting and providing configurations for them can quickly become too long. Because of this fact, and because other widgets are expected to be introduced that also have many configurations, swshi provides an alternative way to provide instructions defining the widget to be used and its configurations.

We'll teach you this way using a float entry as an example.

First, you need to mark the line with a `// swshi: ` comment providing a custom identifer:

```glsl
const float intensity = 0.6 // swshi: extra-defs-id=my_float_entry
```

Then, anywhere else in the file you put a multiline comment providing extra definitions. We recommend placing this comment either right after the line with the custom indentifier (perhaps with an empty line between them for extra readability) or at/near the very end of the file. You can create as many of those multiline comments as you wish or you can create a single one containing definitions for multiple ids. Here's the multine comment for the `my_float_entry` id we defined above:

```glsl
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
```

As can be seen in the multiline comment, it starts with `/* swshi-extra-defs:`. Then, it contains the definitions for each id (a single `my_float_entry` id in this case). Note that the parts of the definitions are separated by indentation.

First, with no indentation you put the id (in this case `my_float_entry`), then you provide the name of the widget in the next level of indentation (in this case `float entry`) and finally in the last level of indentation you provide the `key=value` pairs.

In summary, we want our `my_float_entry` widget to be a `float entry` widget, with the number of decimal digits being `2` (this is the same as the `ndigits` parameter of Python's built-in function `round()`), a minimum allowed value of `.0`, maximum allowed value of `1.` and various other configurations that define the precision of incrementing/decrementing the value via dragging or clicking the buttons on its sides.

Now that we have...

1. a single-line comment marking the line where we want to put our widget and providing an id to identify it (`// swshi: extra-defs-id=my_float_entry`)
1. a multiline comment starting with `/* swshi-extra-defs:` providing the widget name and respective configurations shown previously

...this is the resulting widget:

![float entry with custom configuration retrieve from a swshi-extra-defs multiline comment](https://i.imgur.com/LLWsPWc.gif)

Although not used in the examples above, the entries also have a `width` configuration you can use to control the width of the editing area.


#### rgb/color selector

The rgb or color selector widget, as the name implies, allows one to pick a color. It stands in for the first 03 (three) comma-separated floats in a GLSL line. Here's how to request it:

```glsl
vec4 color = vec4(1.0, 1.0, 1.0, 1.0); // swshi: rgb
```

![rgb widget in action](https://i.imgur.com/GyvWz7o.gif)

Ironically, despite the name (rgb), it doesn't include red/green/blue controls yet, but they should be included in one of the next rounds of development, including a control for the alpha channel. However, because GUIs based on the GUIFT/stand-in widgets approach are very versatile, you can actually already do so with some creativity:

```glsl
float red = 1.0; // swshi: unit float slider
float green = 1.0; // swshi: unit float slider
float blue = 1.0; // swshi: unit float slider
float alpha = 1.0; // swshi: unit float slider

vec4 color = vec4(red, green, blue, alpha);
```

With the example above, you get 4 controls for each component of a rgba color. Remember that you can even provide extra `value_range` configurations to the unit float sliders above in order to increase the precision of the value for each component.


## Installing/launching
 
To launch and use this app you can either install it with `pip` or just download the source and launch it as a standalone/portable application (that is, without installing it).


### Installing with pip

If you want to install it, just execute the command below. It will install the app and also, if not available yet, its dependencies ([panda3d][] and [Pygments][]).
 
```
pip install --upgrade --pre p3dswshi
```

> [!IMPORTANT]
> By default, if you remove the `--pre` option, the `pip` command above won't install pre-releases (alpha, beta, release candidate, etc.). If the version you want to install is a pre-release version though, make sure to include the `--pre` option: `pip install --upgrade --pre p3dswshi`. An alternative is to simply specify the desired version: for instance, if you want `1.0.0b1`, just execute `pip install p3dswshi==1.0.0b1`. By the time this README is first published, only a beta pre-release will likely be available, so make sure to use the `--pre` option in case trying to install the app without it doesn't work.

If everything goes well, after installing you should be able to launch the app by typing `p3dswshi` or `python -m p3dswshi` in your command line (or `python3 -m p3dswshi` depending on your system).


### Using p3dswshi as a standalone/portable app (without installing it)

If you want to use p3dswshi without installing it, you'll need 02 things:

- to have Python installed in your system along with the [panda3d][] and [Pygments][] libraries;
- to download the repository;

Then there's 02 ways to launch the app:

1. you can execute the `run.py` script at the top of the repository; or
1. within a terminal, go to top level directory (where you can see the inner `p3dswshi` folder and other files like the `README.md`) and run `python -m p3dswshi` or `python3 -m p3dswshi`, depending on your system.


## Roadmap

Having reached a v1.0.0, even though we are still in beta pre-release, the software already features a stable API and it should only be changed in backward-compatible ways, that is, it should only receive new features, refactoring passes, increments and the eventual fixes.

Most of the increments are expected to be new widgets to provide even more editing capabilities to users.

A version 2 could eventually be made one day, but not in the foreseeable future and only if the feedback and experience/knowledge gathered until then justifies such version. Until then, we expect to only keep adding new features and widgets.

One of the new features I'm considering is the ability to assign multiple stand-in widgets to the same value/set of values. This way users would have access to multiple meaningfully different ways to change those values. I'm still thinking about it though, not only the design, but whether it is worth or not.


## Contributing

> [!IMPORTANT]
> Use the `develop` branch for submitting PRs, not the `main` branch. No AI-generated/assisted contributions are allowed.

Everyone is welcome to suggest and contribute changes. AI-generated/assisted code, visuals, writing (including translations) are not allowed.

If the proposed change is small enough, you can submit your pull request (PR) for analysis right away to the `develop` branch and it will be answered ASAP.

For larger changes, please create a discussion first in order to make sure the planned changes are aligned with the design planned for the app.

Please, if submitting a pull request, use the `develop` branch, not the `main` branch. This way it is easier to refine/complement your changes before merging them with `main`.



## Issues


### Urgent/critical issues

If you find a bug that...

- crashes the app
- causes the app or a feature to malfunction or not work at all

...then, please, use [GitHub issues][] to submit an issue as soon as possible.

Please, include as much information as you can:

- your operating system;
- your Python version;
- what was your goal;
- the steps that resulted in the problem;
- screenshots/videos, if applicable.

Nevertheless, never hesitate to ask for help, even if you don't have much info about the problem or don't have any technical expertise.


### Minor issues

If however, the problem is not as serious/urgent, that is, it doesn't cause the app to crash or malfunction, then, please, open a discussion on [GitHub discussions][] instead. There's a dedicated category for this kind of problem called "Minor issue".

It doesn't mean your issue is any less important. It is just that for this app and other Indie Smiths's repos we use [GitHub issues][] exclusively for things that crash the app or otherwise prevent the user from doing something that is supposed to be available (things that cause crashes or malfunctioning). Usually, when such a critical issue appears, any other work is paused and all attention is given to that issue so that it can be fixed ASAP.

This measure is taken for the benefit of the users: by doing things this way, whenever you have an urgent/critical issue, it won't be mixed with and compete for time with other less urgent matters. It will be easier identify/manage and schedule time to solve the issue.

Minor issues, suggestions of improvements, feature requests, feedback about bad experiences, etc. are all important, but we don't regard them as **issues**. That is, they don't have the same urgency as something that crashes the app or causes it to malfunction. This is why we use [GitHub discussions][] for the less urgent stuff. They'll be tended to all the same, just not with the same urgency.

Of course, [GitHub discussions][] is used for many other important stuff as well, as we'll see in the next section.


## Discussions/forum

Consider [GitHub discussions][] as the official online forum for this app.

It is used for many things like announcements to the community, to list planned/requested features, to communicate and discuss current work, etc.

If you have...

- feedback;
- suggestions;
- ideas;
- concerns;
- questions;
- constructive criticism;
- minor issues that don't cause the app to crash or malfunction;

...you are encouraged to post there.


## Contact

Contact me any time via [Twitter/X][] or [email][].

You are also welcome on the Indie Smiths's [discord server][].


## Patreon and donations

Please, support this app and other useful apps of the Indie Smiths project by becoming our patron on [patreon][]. You can also make recurrent donations using [GitHub sponsors][], [liberapay][] or [Ko-fi][].

Both [GitHub sponsors][] and [Ko-fi][] also accept one-time donations.

Any amount is welcome and helps. Check the project's [donation page][] for all donation methods available.


## License

This app's source is dedicated to the public domain with [The Unlicense][].

The fonts that ship with this app (Noto Sans and Elusive icons fonts) are used within the terms of their license, the [Open Font License][].

The "no-ai" icon shown in the splash visuals is a [CC0 license][] asset from [freesvg.org](https://freesvg.org/no-ai-icons).

The following visuals, also shown in the splash visuals shown on launch are mine:

- p3dswshi logo (the sushi pieces with a few green leaves);
- Kennedy Richard "KR" logo;
- Indie Smiths project logo (small hammer);

Please, don't use them for questionable ends. Use them only as references to the stuff they represent.


## Sibling projects

The creator/maintainer of this app (Kennedy) created and maintains other open-source projects as well. Because he has to split his time between them, it often takes a few months (sometimes more) for new work to be done in some of them. Even so, they are all active projects that he intends to complete.

One of them is [Bionic Blue](https://github.com/IndieSmiths/bionicblue), an action platformer game made with the pygame-ce library. The first fully playable mission is already available. Here's a brief GIF showing the first few seconds of the mission:

<p align="center">
<a href="https://github.com/IndieSmiths/bionicblue"><img alt="Bionic Blue game screenshot" src="https://i.imgur.com/L9J1poV.gif" /></a>
</p>


[Kennedy Richard Silva Guerra]: https://kennedyrichard.com
[panda3d]: https://github.com/panda3d/panda3d
[Pygments]: https://pygments.org
[Indie Smiths]: https://indiesmiths.com

[Twitter/X]: https://x.com/KennedyRichard
[email]: mailto:kennedy@kennedyrichard.com
[discord server]: https://indiesmiths.com/discord

[patreon]: https://patreon.com/KennedyRichard
[GitHub sponsors]: https://github.com/sponsors/KennedyRichard
[liberapay]: https://liberapay.com/KennedyRichard
[Ko-fi]: https://ko-fi.com/kennedyrichard
[donation page]: https://indiesmiths.com/donate

[GitHub issues]: https://github.com/IndieSmiths/p3dswshi/issues
[GitHub discussions]: https://github.com/IndieSmiths/p3dswshi/discussions

[The Unlicense]: https://unlicense.org/
[Open Font License]: https://en.wikipedia.org/wiki/SIL_Open_Font_License
[CC0 license]: https://creativecommons.org/publicdomain/zero/1.0/
