# p3dswshi (Panda3D sushi) - Edit/visualize GLSL code/shaders in Panda3D via custom widgets (GUIFT interface)

<!--
### TODO
### create and publish media about stand-in widgets, then add link to it here where it is missing
-->

`swshi` stands for **S**tand-in **W**idget **SH**ader **I**nterface and is also the Welsh word for sushi. I recommend reading this [brief essay on stand-in widgets/GUIFT interfaces]() to understand what they are and their purpose.

<!--
### TODO
### add screenshot here showing text, widgets and visualization on background of it all
-->

It is a simple Panda3D app that servers as a visual interface for creating and experimenting with shaders.

p3dswshi is made with pure Python on top of the [panda3d][] framework (and a bit of the excellent [Pygments][] library as well), by [Kennedy Richard Silva Guerra][] (born in 1990), as part of the [Indie Smiths][] project (which is just a fancy name for the collection of his open-source projects).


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


## Installation/usage
 
To launch and use this app you can either install it with `pip` or just download the source and launch it as a standalone/portable application (that is, without installing it).


### Installing with pip

If you want to install it, just execute the command below. It will install the app and also, if not available yet, its dependencies ([panda3d][] and [Pygments][]).
 
```
pip install --upgrade --pre p3dswshi
```

> [!IMPORTANT]
> By default, if you remove the `--pre` option, the `pip` command above won't install pre-releases (alpha, beta, release candidate, etc.). If the version you want to install is a pre-release version though, make sure to include the `--pre` option: `pip install --upgrade --pre p3dswshi`. An alternative is to simply specify the desired version: for instance, if you want `1.0.0b1`, just execute `pip install p3dswshi==1.0.0b1`.

If everything goes well, after installing you should be able to launch the app by typing `p3dswshi` or `python -m p3dswshi` in your command line (or `python3 -m p3dswshi` depending on you system).


### Using Nodezator as a standalone/portable app (without installing it)

If you want to use p3dswshi without installing it, you'll need 02 things:

- to have Python installed in your system along with the [panda3d][] and [Pygments][] libraries;
- to download p3dswshi's source (the `p3dswshi` folder at the top level of this repository).

Then, to launch the app, you just need to go to the location where you put the `p3dswshi` folder containing the source (not inside it), open the command line and run `python -m p3dswshi` or `python3 -m p3dswshi`, depending on your system.



## Contributing

Everyone is welcome to suggest and contribute changes.

If the proposed change is small enough, you can submit your pull request (PR) for analysis right away to the `develop` branch and it will be answered ASAP.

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

It doesn't mean your issue is any less important. It is just that for this app and other Indie Smiths's repos we use [GitHub issues][] for things that crash the app or otherwise prevent the user from doing something that is supposed to be available (things that cause crashes or malfunctioning). Usually, when such a critical issue appears, any other work is paused and all attention is given to that issue so that it can be fixed ASAP.

This measure is taken for the benefit of the users: by doing things this way, whenever you have an urgent/critical issue, it won't compete for time with other less urgent matters. We'll be able to promptly schedule time to solve the issue.

Minor issues, suggestions of improvements, feature requests, feedback about bad experiences, etc. are all important, but they don't have the same urgency as something that crashes the app or causes it to malfunction. This is why we use [GitHub discussions][] for the less urgent stuff. They'll be tended to all the same, just not with the same urgency.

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
