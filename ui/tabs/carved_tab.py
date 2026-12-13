"""CarvedTabMixin — deleted-record candidates carved from the case's msgstore.db.

Every row is a candidate, never a confirmed message: the carver recovers
values from unallocated space and old -wal/-journal page images without knowing
their table or row; rows that repeat a current row are marked "live duplicate".
"""

import os
import stat
import threading

from ui.common import (
    ctk,
    fd,
    mb,
    theme,
    tk,
)
from modules import carver, export

_SHOW = 5000   # rows rendered at once, for responsiveness


class CarvedTabMixin:
    def _build_carved_tab(self, tab):
        ctk.CTkLabel(tab, text="◆ DELETED RECORDS (carved candidates) ◆", font=theme.FONT_LABEL,
                     text_color=theme.ACCENT_GREEN).pack(pady=(10, 2))
        ctk.CTkLabel(tab, text=export.CARVED_NOTICE, font=theme.FONT_MONO_SMALL,
                     text_color=theme.TEXT_MUTED, wraplength=820, justify="left").pack(padx=20, anchor="w")
        top = ctk.CTkFrame(tab, fg_color="transparent"); top.pack(fill="x", padx=20, pady=6)
        self.carve_button = ctk.CTkButton(top, text="Carve msgstore.db", command=self._run_carve)
        self.carve_button.pack(side="left", padx=4)
        ctk.CTkButton(top, text="Export TXT", width=100,
                      command=lambda: self._export_carved("txt")).pack(side="left", padx=4)
        ctk.CTkButton(top, text="Export XLSX", width=100,
                      command=lambda: self._export_carved("xlsx")).pack(side="left", padx=4)
        self.carve_count = ctk.CTkLabel(tab, text="", font=theme.FONT_MONO_SMALL, text_color=theme.TEXT_MUTED)
        self.carve_count.pack(padx=20, anchor="w")
        self.carve_view = ctk.CTkTextbox(tab, font=theme.FONT_MONO_SMALL, fg_color=theme.BG_INPUT,
                                         text_color=theme.ACCENT_GREEN)
        self.carve_view.pack(fill="both", expand=True, padx=20, pady=(4, 16))
        self._carved, self._carved_src = [], None

    def _run_carve(self):
        db = self.session.get("msgstore_path") or fd.askopenfilename(
            title="Select decrypted msgstore.db", filetypes=[("SQLite DB", "*.db")])
        if not db:
            return
        if self.case and os.path.abspath(db).startswith(self.case.evidence_dir):
            try:   # never read evidence directly: carve a verified copy (with its -wal/-journal)
                for suf in ("-wal", "-journal"):
                    stale = os.path.join(self.case.working_dir, os.path.basename(db) + suf)
                    if os.path.exists(db + suf):
                        self.case.working_copy(db + suf)
                    elif os.path.exists(stale):   # left from an earlier copy: not this database's
                        os.chmod(stale, stat.S_IWRITE | stat.S_IREAD)
                        os.remove(stale)
                db = self.case.working_copy(db)
            except Exception as e:
                mb.showerror("Case error", str(e)); return
        self.carve_button.configure(state="disabled", text="Carving…")

        def worker():
            try:
                recs = carver.carve_logged(db, os.path.dirname(os.path.abspath(db)))
                self._run_on_main(lambda: self._show_carved(recs, db))
            except Exception as e:
                self._run_on_main(lambda err=str(e): mb.showerror("Carve error", err))
            finally:
                self._run_on_main(lambda: self.carve_button.configure(state="normal",
                                                                      text="Carve msgstore.db"))

        threading.Thread(target=worker, daemon=True).start()

    def _show_carved(self, recs, db):
        self._carved, self._carved_src = recs, db
        self.carve_view.delete("1.0", tk.END)
        self.carve_view.insert(tk.END, "\t".join(export.CARVED_HEADER) + "\n")
        for row in list(export._carved_rows(recs))[:_SHOW]:
            self.carve_view.insert(tk.END, "\t".join(str(c) for c in row) + "\n")
        extra = f" (showing first {_SHOW})" if len(recs) > _SHOW else ""
        self.carve_count.configure(text=f"{len(recs)} candidate(s) from {os.path.basename(db)}{extra}")

    def _export_carved(self, kind):
        if not self._carved_src:
            mb.showwarning("Nothing to export", "Carve a database first."); return
        start = self.case.exports_dir if getattr(self, "case", None) else None
        path = fd.asksaveasfilename(defaultextension=f".{kind}", initialdir=start,
                                    initialfile=f"carved_candidates.{kind}",
                                    filetypes=[(kind.upper(), f"*.{kind}")])
        if path:
            fn = export.export_carved_txt if kind == "txt" else export.export_carved_xlsx
            fn(self._carved, self._carved_src, path)
            mb.showinfo("Exported", f"Carved candidates written to:\n{path}")
