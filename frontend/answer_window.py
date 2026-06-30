"""Answer panel — displays result file + allows download."""
import tkinter as tk
from tkinter import filedialog
import requests
import mimetypes
import magic # pip install python-magic



class AnswerWindow(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")

        # ================= FILE LABEL =================
        self.file_label = tk.Label(
            self,
            text="",
            font=("Arial", 14, "bold"),
            fg="#1a1a1a",
            bg="white",
            cursor="hand2"
        )
        self.file_label.pack(anchor="nw", padx=20, pady=20)

        self.file_label.bind("<Button-1>", self._save)

        # ================= HINT =================
        self.hint = tk.Label(
            self,
            text="Click file to download",
            font=("Arial", 10),
            fg="gray",
            bg="white"
        )
        self.hint.pack(anchor="nw", padx=22)

        self._content = None
        self._filename = "data.csv"

    # ================= DISPLAY RESULT =================
    def display(self, response: requests.Response):
        self._content = response.content

        # Try Content-Disposition first
        cd = response.headers.get("Content-Disposition")
        if cd and "filename=" in cd:
            self._filename = cd.split("filename=")[1].strip('"')
        else:
            # Otherwise infer extension from Content-Type
            dataset = response.headers.get("X-Dataset", "file")
            # magic actually looks at the actual byte data in the file
            content_type = magic.from_buffer(self._content, mime=True)
            # Mimetype just labels what the user who sent the file thinks it is
            ext = mimetypes.guess_extension(content_type) or ""
            self._filename = f"{dataset}{ext}"

        self.file_label.config(text=self._filename)

    # ================= SAVE FILE =================
    def _save(self, event=None):
        if not self._content:
            return
        
        path = filedialog.asksaveasfilename(
            initialfile=self._filename
        )

        if path:
            with open(path, "wb") as f:
                f.write(self._content)