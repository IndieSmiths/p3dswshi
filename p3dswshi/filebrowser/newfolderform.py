"""Facility for form to create new folder."""

### standard library imports

from functools import partial

from pathlib import Path


### third-party imports

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import CardMaker, TextNode


### local imports

from ..config import REFS

from ..p3dsetup import (
    MONO_SANS_FONT,
    FONT_SCALE,
    base,
    get_mouse_pos,
    gui_anchor_np,
    Layers2D,
)

from ..pixel2dnputils.posmgmt import NodePath2DPosManager
from ..pixel2dnputils.visualstools import PANEL_BG_NP_GETTER_MAP



INITIAL_TEXT = "Type folder name here"

class NewFolderForm:
    """Form for user to create new folder."""

    def __init__(self):

        np = self.np = gui_anchor_np.attachNewNode('new folder form')
        np.set_bin('fixed', int(Layers2D.TEMPORARY_PANELS))

        np.detachNode()

        self.pm = NodePath2DPosManager(np)

        ###

        width, height = (400, round(FONT_SCALE * 5))
        color = (.8, .8, .8)

        body_np = PANEL_BG_NP_GETTER_MAP[(width, height, color)]()
        np.attachNewNode(body_np.node())

        body_pm = self.body_pm = NodePath2DPosManager(body_np)

        body_pm.center = (
            base.win.getXSize() // 2,
            -(base.win.getYSize() // 2),
        )

        title_osct = (

            OnscreenText(
                parent=np,
                text="Create new folder",
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, 0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )
            
        )

        title_osct_pm = NodePath2DPosManager(title_osct)

        title_osct_pm.topleft =(
            body_pm.left + 5,
            body_pm.top - 5,
        )

        _text_body_card = CardMaker("form text body")
        _text_body_card.setFrame(0, 390, -(round(FONT_SCALE*1.4)), 0)

        text_body_np = self.text_body_np = (
            np.attachNewNode(_text_body_card.generate())
        )
        text_body_np.setColor(.7, .7, .7, 1.)

        text_body_pm = self.text_body_pm = NodePath2DPosManager(text_body_np)

        text_body_pm.topleft = (
            body_pm.left + 5,
            title_osct_pm.bottom - 5,
        )

        ###

        folder_name_osct = self.folder_name_osct = (

            OnscreenText(
                parent=np,
                text=INITIAL_TEXT,
                font=MONO_SANS_FONT,
                scale=FONT_SCALE,
                pos=(0, 0), # bottomleft
                fg=(.1, .1, .1, 1.),
                align=TextNode.ALeft,
                mayChange=True,
            )
            
        )

        folder_name_osct_pm = NodePath2DPosManager(folder_name_osct)

        folder_name_osct_pm.bottomleft = (

            text_body_pm.left + 2,
            text_body_pm.bottom + 1,

        )

        ###

        cbnp = self.cancel_button_np = np.attachNewNode('cancel button')
        obnp = self.ok_button_np = np.attachNewNode('ok button')

        for text, bnp in (
            ("Cancel", cbnp),
            ("Ok", obnp),
        ):

            for fg, bg in (

                # normal visual

                (
                    (.1, .1, .1, 1.),
                    (.8, .8, .8, 1.),
                ),

                # pressed visual

                (
                    (.1, .1, .1, 1.),
                    (.6, .6, .6, 1.),
                ),

            ):

                OnscreenText(
                    parent=bnp,
                    text=text,
                    font=MONO_SANS_FONT,
                    scale=FONT_SCALE,
                    pos=(0, -0), # bottomleft
                    fg=fg,
                    bg=bg,
                    align=TextNode.ALeft,
                    mayChange=True,
                )


        ###

        cb_pm = self.cancel_button_pm = NodePath2DPosManager(cbnp)
        ob_pm = self.ok_button_pm = NodePath2DPosManager(obnp)

        ob_pm.bottomright = (
            body_pm.right - 5,
            body_pm.bottom + 5,
        )

        cb_pm.midright = (
            ob_pm.left - 20,
            ob_pm.centery,
        )

        ###

        for button in (cbnp, obnp):

            button.setTag('is_pressed', 'False')
            button.children[1].hide()

        text_body_np.setTag('is_pressed', 'False')
 
        self.event_handler_map = {
            'mouse1': self.on_mouse_click,
            'mouse1-up': self.on_mouse_release,
            'enter': self.confirm,
            'escape': self.cancel,
        }

    def prepare(self, current_dir):
        self.current_dir = current_dir

    def enter(self):

        if not self.np.hasParent():
            gui_anchor_np.attachNewNode(self.np.node())

        for event_name, handler in self.event_handler_map.items():
            base.accept(event_name, handler)

    def update(self):
        pass

    def on_mouse_click(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.body_pm.collidepoint(x, y):
            return

        if self.text_body_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.text_body_np,
                self.text_body_pm,
                "text body",
            )

        elif self.ok_button_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.ok_button_np,
                self.ok_button_pm,
                "ok button",
            )

        elif self.cancel_button_pm.collidepoint(x, y):

            self.set_watch_pressed_task(
                self.cancel_button_np,
                self.cancel_button_pm,
                "cancel button",
            )

    def set_watch_pressed_task(self, np, pm, name):

        np.setTag('is_pressed', 'True')

        if np is not self.text_body_np:

            np.children[0].hide()
            np.children[1].show()
        
        base.taskMgr.add(

            partial(self.watch_pressed, (np, pm)),

            f"watch pressed {name} in create folder form",

        )

    def watch_pressed(self, np_pm_pair, task):

        np, pm = np_pm_pair

        if np.getTag('is_pressed') == 'False':

            if np is not self.text_body_np:

                np.children[0].show()
                np.children[1].hide()

            return task.done

        elif (
            (mouse_pos := get_mouse_pos()) is None
            or not pm.collidepoint(*mouse_pos)
        ):

            np.setTag('is_pressed', 'False')

            if np is not self.text_body_np:

                np.children[0].show()
                np.children[1].hide()

            return task.done

        return task.cont

    def on_mouse_release(self):

        if (mouse_pos := get_mouse_pos()) is None:
            return

        x, y = mouse_pos

        if not self.body_pm.collidepoint(x, y):
            return

        if self.ok_button_pm.collidepoint(x, y):

            if self.ok_button_np.getTag('is_pressed') == 'True':

                self.ok_button_np.setTag('is_pressed', 'False')
                self.confirm()

        elif self.cancel_button_pm.collidepoint(x, y):

            if self.cancel_button_np.getTag('is_pressed') == 'True':

                self.cancel_button_np.setTag('is_pressed', 'False')
                self.cancel()

        elif self.text_body_pm.collidepoint(x, y):

            if self.text_body_np.getTag('is_pressed') == 'True':

                self.text_body_np.setTag('is_pressed', 'False')

                folder_name_text = self.folder_name_osct.getText()

                REFS.states.typing.prepare(

                    text=(
                        ""
                        if folder_name_text == INITIAL_TEXT
                        else folder_name_text
                    ),

                    body_pm=self.text_body_pm,
                    fallback_state=self,
                    text_receiver_func=self.process_typed_text,
                    on_entry=self.hide_text_body_contents,
                    on_exit=self.show_text_body_contents,

                )

            REFS.next_state = REFS.states.typing


    def process_typed_text(self, text):
        self.folder_name_osct.setText(text)

    def hide_text_body_contents(self):
        self.folder_name_osct.hide()

    def show_text_body_contents(self):
        self.folder_name_osct.show()

    def confirm(self):

        ### retrieve folder name and return early if it is empty

        folder_name = self.folder_name_osct.getText()

        if not folder_name:
            return

        ### proceed with creation of folder

        new_folder_path = self.current_dir / folder_name

        ## try creating path ('exist_ok' set to False
        ## causes an error to be raised if path already
        ## exists)

        try:
            Path.mkdir(new_folder_path, exist_ok=False)

        ## report error message if error occurs

        except Exception as err:

            print(
                "An error prevented the folder from being created:",
                str(err)
            )

        ## if the folder is created, though, mark the new folder path
        ## to be selected and trigger entering the file browser update
        ## loop

        else:

            REFS.states.file_browser.to_select = new_folder_path
            REFS.next_state = REFS.states.file_browser

    def cancel(self):
        REFS.next_state = REFS.states.file_browser

    def exit(self):

        if REFS.next_state != REFS.states.typing:
            self.np.detachNode()

        for event_name in self.event_handler_map:
            base.ignore(event_name)


new_folder_form = NewFolderForm()
