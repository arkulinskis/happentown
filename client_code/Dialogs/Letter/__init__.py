from anvil import *

from ._anvil_designer import LetterTemplate
from ... import ht, state

LANGS = {"en": "English", "fr": "Français", "lv": "Latviešu"}
POSITIONS = {"object": "Object", "support": "Support", "question": "Ask"}


class Letter(LetterTemplate):
    """Dialog: a drafted letter to the clerk about a case (draft_letter), in English, French or Latvian, with the
    person's position. Editable, then copied or downloaded; nothing is sent from the app."""

    def __init__(self, case=None, **properties):
        super().__init__(**properties)
        self.case = case or {}
        self.lang = "fr" if self.case.get("city") == "mtl" else "lv"
        self.position = "object"
        self.edited = False
        self.intro.text = "About %s, %s." % (self.case.get("ref", ""), self.case.get("title", ""))
        state.set_control_attr(self.letter_box, "aria-label", "The letter")
        self._draft()

    def _draft(self):
        ht.seg({"en": self.l_en, "fr": self.l_fr, "lv": self.l_lv}, self.lang, LANGS)
        ht.seg({"object": self.p_object, "support": self.p_support, "question": self.p_question}, self.position,
               POSITIONS)
        r = state.call("draft_letter", self.case.get("id"), self.lang, self.position)
        if r:
            self.letter_box.text = r["text"]
            self.edited = False

    def _switch(self, lang=None, position=None):
        if self.edited and not confirm("Start a fresh letter? Your edits will be replaced.", buttons=[("Start fresh", True), ("Keep editing", False)]):
            return
        self.lang = lang or self.lang
        self.position = position or self.position
        self._draft()

    @handle("letter_box", "change")
    def letter_box_change(self, **event_args):
        self.edited = True

    @handle("l_en", "click")
    def l_en_click(self, **event_args):
        self._switch(lang="en")

    @handle("l_fr", "click")
    def l_fr_click(self, **event_args):
        self._switch(lang="fr")

    @handle("l_lv", "click")
    def l_lv_click(self, **event_args):
        self._switch(lang="lv")

    @handle("p_object", "click")
    def p_object_click(self, **event_args):
        self._switch(position="object")

    @handle("p_support", "click")
    def p_support_click(self, **event_args):
        self._switch(position="support")

    @handle("p_question", "click")
    def p_question_click(self, **event_args):
        self._switch(position="question")

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        if ht.copy_text(self.letter_box.text or ""):
            state.toast("Letter copied. Paste it into an email to the clerk.", "ok")
        else:
            state.toast("Your browser blocked copying. Select the text and copy it by hand.", "error")

    @handle("download_button", "click")
    def download_button_click(self, **event_args):
        ht.download_text(self.letter_box.text or "", "%s-letter-%s.txt" % (self.case.get("ref", "case"), self.lang))

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)
