import datetime

from anvil import *

from ._anvil_designer import DeskTemplate
from ... import ht, state

SAMPLE = {
    "mtl": {"body": "Conseil d'arrondissement du Plateau-Mont-Royal (démo)",
            "title": "Ordre du jour, séance ordinaire (exemple fictif)", "title_en": "Agenda, regular sitting (fictional example)",
            "text": "20.01 Demande de permis de café-terrasse de 24 places devant le 4210, rue Saint-Denis. "
                    "Les commentaires du public sont reçus jusqu'au 15 janvier 2027.\n\n"
                    "40.03 Ordonnance de travaux de réfection de chaussée sur l'avenue du Mont-Royal Est, entre la rue "
                    "Saint-Hubert et la rue de Mentana. Entrave prévue du 2 au 20 février 2027.\n\n"
                    "40.05 Dérogation mineure pour l'agrandissement d'un bâtiment de 3 à 4 étages au 4450, rue "
                    "De Lanaudière. Audience publique le 12 janvier 2027."},
    "rix": {"body": "Rīgas domes Pilsētas attīstības komiteja (demo)",
            "title": "Sēdes darba kārtība (izdomāts piemērs)", "title_en": "Meeting agenda (fictional example)",
            "text": "1. Par terases izvietošanu Tērbatas ielā 9, 18 sēdvietas, no 1. maija līdz 30. septembrim. "
                    "Priekšlikumus var iesniegt līdz 2027. gada 20. janvārim.\n\n"
                    "2. Par ielas seguma atjaunošanu Brīvības ielā posmā no Elizabetes ielas līdz Ģertrūdes ielai. "
                    "Darbi plānoti no 2027. gada 1. marta.\n\n"
                    "3. Par koku ciršanu Kronvalda parkā (3 koki) saistībā ar celiņa pārbūvi. Publiskā apspriešana "
                    "2027. gada 18. janvārī."},
}


class Desk(DeskTemplate):
    """#desk (admin only): enter a paper. 1. its details and text; 2. the reader's drafts (rules, then Claude when the
    App Secret anthropic_api_key is set), each kept or dropped; then publish_paper puts them on the record and judges
    them against every watch. Below: the papers on the record, with Remove."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        self.city = "mtl"
        m = ht.meta()
        self.kind_box.items = [(k["label"], k["key"]) for k in m["kinds"]]
        self.kind_box.selected_value = "minutes"
        self.date_box.date = datetime.date.today()
        self.drafts_sec.visible = False
        self.message.visible = False
        self._city()
        st = state.call_quiet("reader_status")
        if st:
            self.reader.text = ("Reader: rules + Claude (%s)" % st["model"]) if st["claude"] else \
                "Reader: rules only (add the App Secret anthropic_api_key for Claude)"
        self.pc_key_field.visible = False
        self.pc_copy.visible = False
        self._pc()
        self.mis_panel.add_event_handler("x-changed", self._misreadings)
        self._misreadings()
        self._papers()

    def _misreadings(self, **event_args):
        d = state.call_quiet("list_misreadings") or {"items": []}
        self.mis_panel.items = d["items"]
        self.mis_note.text = "Compare each one with the paper. Reports about a private person come first." if d["items"] else "None waiting."

    def _pc(self):
        st = state.call_quiet("intake_status")
        on = bool(st and st["connected"])
        self.pc_remove.visible = on
        self.pc_create.text = "Make a new key" if on else "Create a key"
        if not on:
            self.pc_note.text = ("Let your computer collect the official papers and enter them here. Create a key, then paste "
                                 "it into the HappenTown window on your computer.")
        elif st["last"]:
            self.pc_note.text = "Connected. %s entered, the last one on %s." % (
                state.plural(st["papers"], "paper"), ht.long_date(st["last"][:10]))
        else:
            self.pc_note.text = "A key exists. Nothing has been sent with it yet."

    @handle("pc_create", "click")
    def pc_create_click(self, **event_args):
        if self.pc_remove.visible and not confirm("Make a new key? The old one stops working at once.",
                                                  buttons=[("Make a new key", True), ("Keep the old one", False)]):
            return
        r = state.call("intake_key_create")
        if r:
            self._pc()
            self.pc_key.text = r["key"]
            self.pc_key_field.visible = True
            self.pc_copy.visible = True

    @handle("pc_copy", "click")
    def pc_copy_click(self, **event_args):
        if ht.copy_text(self.pc_key.text):
            state.toast("Key copied.", "ok")

    @handle("pc_remove", "click")
    def pc_remove_click(self, **event_args):
        if confirm("Disconnect? Your computer can't add papers until you create a new key.",
                   buttons=[("Disconnect", True), ("Stay connected", False)]) and state.call("intake_key_remove"):
            self.pc_key_field.visible = False
            self.pc_copy.visible = False
            self._pc()

    def _city(self):
        ht.seg({"mtl": self.c_mtl, "rix": self.c_rix}, self.city, {"mtl": "Montréal", "rix": "Riga"})

    def _papers(self):
        d = state.call_quiet("list_papers_admin")
        if d:
            self.papers_panel.items = d["papers"]

    def _meta(self):
        return {"city": self.city, "kind": self.kind_box.selected_value, "body": self.body_box.text or "",
                "title": self.title_box.text or "", "title_en": self.title_en_box.text or "",
                "published": self.date_box.date.isoformat() if self.date_box.date else "",
                "pages": self.pages_box.text or 1, "source_url": self.source_box.text or ""}

    def _say(self, text):
        self.message.text = text or ""
        self.message.visible = bool(text)
        if text:
            state.live(self.message, urgent=True)

    @handle("c_mtl", "click")
    def c_mtl_click(self, **event_args):
        self.city = "mtl"
        self._city()

    @handle("c_rix", "click")
    def c_rix_click(self, **event_args):
        self.city = "rix"
        self._city()

    @handle("sample_button", "click")
    def sample_button_click(self, **event_args):
        s = SAMPLE[self.city]
        self.body_box.text, self.title_box.text, self.title_en_box.text = s["body"], s["title"], s["title_en"]
        self.text_box.text = s["text"]
        self.pages_box.text = "3"
        self.kind_box.selected_value = "agenda"

    @handle("read_button", "click")
    def read_button_click(self, **event_args):
        self._say("")
        r = state.call_quiet("read_paper", self._meta(), self.text_box.text or "")
        if not r:
            self._say("The reader couldn't be reached. Try again.")
            return
        if not r.get("ok"):
            self._say(r.get("error") or "The reader couldn't read that.")
            return
        self.drafts_panel.items = r["drafts"]
        self.drafts_note.text = "%s in %s, read by %s. Untick what shouldn't go on the record; fix titles and summaries." % (
            state.plural(len(r["drafts"]), "finding"), state.plural(r["items"], "agenda item"), r["by"])
        self.drafts_sec.visible = True
        state.focus(self.publish_button)

    @handle("publish_button", "click")
    def publish_button_click(self, **event_args):
        drafts = list(self.drafts_panel.items or [])
        r = state.call("publish_paper", self._meta(), self.text_box.text or "", drafts)
        if r:
            state.toast("Entered: %s, %s." % (state.plural(r["findings"], "finding"),
                                              state.plural(r["notices"], "notice")), "ok")
            self.drafts_sec.visible = False
            self.drafts_panel.items = []
            self.text_box.text = ""
            self.title_box.text = ""
            self.title_en_box.text = ""
            self._papers()

    @handle("papers_panel", "x-removed")
    def papers_panel_removed(self, **event_args):
        self._papers()
