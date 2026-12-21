"""The window behind the desktop button. It starts working as soon as it opens; close it when it says it's done."""
import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

from . import base, run, site_api
from .base import StepError, Store, save_settings, settings

WOOD, IVORY, INK, GREEN, RED, MUTED = "#3b2618", "#fbf6ea", "#2a2018", "#1f4a3a", "#8c2f24", "#6b5d4c"


class Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HappenTown morning run")
        self.geometry("860x680")
        self.minsize(640, 480)
        self.configure(bg=IVORY)
        self.store, self.inbox, self.stop, self.busy = Store(), queue.Queue(), threading.Event(), False
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 6))
        style.configure("Main.TButton", background=GREEN, foreground="white")
        style.map("Main.TButton", background=[("active", "#2b6450"), ("disabled", "#9db3aa")])
        style.configure("Horizontal.TProgressbar", background=GREEN, troughcolor="#e6dcc6")
        head = tk.Frame(self, bg=WOOD)
        head.pack(fill="x")
        tk.Label(head, text="HappenTown", font=("Georgia", 20), bg=WOOD, fg="#f3e6cc").pack(side="left", padx=18, pady=12)
        self.state_label = tk.Label(head, text="", font=("Segoe UI", 11), bg=WOOD, fg="#e2cfa6")
        self.state_label.pack(side="right", padx=18)
        self.bar = ttk.Progressbar(self, maximum=100)
        self.bar.pack(fill="x")
        self.key_box = tk.Frame(self, bg=IVORY)
        tk.Label(self.key_box, text="Connect this computer to the website (once): on the Desk page, choose Create a key, copy it, and paste it here.",
                 bg=IVORY, fg=INK, font=("Segoe UI", 10), wraplength=780, justify="left").pack(anchor="w", pady=(12, 6))
        line = tk.Frame(self.key_box, bg=IVORY)
        line.pack(fill="x")
        ttk.Button(line, text="Open the Desk page", command=lambda: webbrowser.open(base.SITE + "/#desk")).pack(side="left")
        self.key_entry = ttk.Entry(line, show="•", font=("Consolas", 11))
        self.key_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.key_entry.bind("<Return>", lambda e: self.connect())
        ttk.Button(line, text="Connect", style="Main.TButton", command=self.connect).pack(side="left")
        self.log_box = tk.Text(self, height=14, bg="white", fg=INK, font=("Segoe UI", 10), relief="flat", padx=14, pady=10, wrap="word", state="disabled")
        self.log_box.tag_config("bad", foreground=RED)
        self.log_box.tag_config("good", foreground=GREEN, font=("Segoe UI", 11, "bold"))
        self.held = tk.Frame(self, bg=IVORY)
        foot = tk.Frame(self, bg=IVORY)
        foot.pack(side="bottom", fill="x", padx=18, pady=12)
        self.held.pack(side="bottom", fill="x", padx=18)
        self.log_box.pack(fill="both", expand=True, padx=18, pady=(14, 8))  # last: the log gives way, the buttons don't
        self.again = ttk.Button(foot, text="Run again", style="Main.TButton", command=self.start)
        self.again.pack(side="right")
        ttk.Button(foot, text="Open the website", command=lambda: webbrowser.open(base.SITE)).pack(side="right", padx=8)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(100, self.pump)
        self.show_held()
        if settings().get("key"):
            self.start()
        else:
            self.ask_key()

    # ---- the key
    def ask_key(self):
        self.state_label.config(text="Not connected yet")
        self.key_box.pack(fill="x", padx=18, before=self.log_box)
        self.key_entry.focus_set()

    def connect(self):
        key = self.key_entry.get().strip()
        try:
            site_api.ping(key)
        except StepError as e:
            messagebox.showerror("HappenTown", str(e), parent=self)
            return
        save_settings(key=key)
        self.key_entry.delete(0, "end")
        self.key_box.pack_forget()
        self.start()

    # ---- the run
    def start(self):
        if self.busy:
            return
        self.busy = True
        self.stop.clear()
        self.again.config(state="disabled")
        self.state_label.config(text="Working")
        self.bar["value"] = 0
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

        def work():
            try:
                rep = run.run(log=lambda s: self.inbox.put(("log", s)), stop=self.stop, store=self.store,
                              progress=lambda n, total: self.inbox.put(("bar", 100 * n / max(1, total))))
                self.inbox.put(("done", rep))
            except site_api.KeyRefused as e:
                self.inbox.put(("key", str(e)))
            except Exception as e:
                self.inbox.put(("stopped", str(e) if isinstance(e, StepError) else "%s: %s" % (type(e).__name__, e)))
        threading.Thread(target=work, daemon=True).start()

    def write(self, text, tag=""):
        self.log_box.config(state="normal")
        self.log_box.insert("end", text + "\n", tag)
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def pump(self):
        while True:
            try:
                what, v = self.inbox.get_nowait()
            except queue.Empty:
                break
            if what == "log":
                self.write(v, "bad" if v.strip().startswith(("Problem", "!")) else "")
                continue
            if what == "bar":
                self.bar["value"] = v
                continue
            self.busy = False
            self.again.config(state="normal")
            if what == "done":
                self.bar["value"] = 100
                self.write("")
                for i, line in enumerate(run.summary(v)):
                    self.write(line, "bad" if line.startswith("Problem") else "good" if i < 2 else "")
                self.state_label.config(text="Done, with problems" if v.problems else "Done")
            else:
                self.write(v, "bad")
                self.state_label.config(text="Stopped")
                if what == "key":
                    self.ask_key()
            self.show_held()
            self.after(200, lambda: self.log_box.see("end"))  # the box above may have shrunk the log
        self.after(150, self.pump)

    # ---- papers waiting for a decision
    def show_held(self):
        for w in self.held.winfo_children():
            w.destroy()
        self.held.config(height=1)
        rows = self.store.waiting("held")
        if not rows:
            return
        row = rows[0]
        box = tk.Frame(self.held, bg="white", highlightbackground="#d8c9a8", highlightthickness=1)
        box.pack(fill="x")
        tk.Label(box, text="Your decision, %d waiting: %s" % (len(rows), row["title"][:90]), bg="white", fg=INK, font=("Segoe UI", 10, "bold"),
                 wraplength=790, justify="left").pack(anchor="w", padx=12, pady=(8, 2))
        for d in row["findings"][:4]:
            tk.Label(box, text="%s\n%s" % (d["title"], d["summary"]), bg="white", fg=INK, font=("Segoe UI", 9), wraplength=790,
                     justify="left").pack(anchor="w", padx=12, pady=(4, 0))
            if d["doubts"]:
                tk.Label(box, text="Why it waits: " + "; ".join(d["doubts"]), bg="white", fg=RED, font=("Segoe UI", 9), wraplength=790,
                         justify="left").pack(anchor="w", padx=12)
        if len(row["findings"]) > 4:
            tk.Label(box, text="and %d more" % (len(row["findings"]) - 4), bg="white", fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=12)
        line = tk.Frame(box, bg="white")
        line.pack(anchor="e", padx=12, pady=8)
        ttk.Button(line, text="Open the paper", command=lambda: webbrowser.open(row["meta"]["url"])).pack(side="left")
        ttk.Button(line, text="Leave it out", command=lambda: self.decide(row, None)).pack(side="left", padx=6)
        ttk.Button(line, text="Publish", style="Main.TButton", command=lambda: self.decide(row, row["findings"])).pack(side="left")

    def decide(self, row, findings):
        if findings is None:
            self.store.update(row["key"], state="skipped", reason="left out by you")
        else:
            try:
                r = run.send_one(self.store, settings().get("key", ""), dict(row, findings=findings))
            except StepError as e:
                messagebox.showerror("HappenTown", str(e), parent=self)
                return
            self.write("Published: %s (%d)" % (row["title"][:80], r["findings"]), "good")
        self.show_held()

    def close(self):
        if self.busy and not messagebox.askyesno("HappenTown", "It's still working. Close anyway? The rest is done next time.", parent=self):
            return
        self.stop.set()
        self.destroy()


def main():
    import socket
    guard = socket.socket()  # only one window at a time
    try:
        guard.bind(("127.0.0.1", 47831))
    except OSError:
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo("HappenTown", "The morning run is already open.")
        return
    Window().mainloop()


if __name__ == "__main__":
    main()
