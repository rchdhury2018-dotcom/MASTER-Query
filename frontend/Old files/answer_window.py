"""Answer window pop-up — shows the returned data + lets user save it."""
import tkinter as tk
from tkinter import scrolledtext, filedialog
from io import BytesIO
import requests
 
class AnswerWindow:
    def __init__(self, parent: tk.Tk, query: str, response: requests.Response):
        self.window = tk.Toplevel(parent)
        self.window.title(f"Answer — {query}")
        self.window.geometry("900x600")
 
        # Header strip — show dataset + date + rows
        header = (
            f"Dataset: {response.headers.get('X-Dataset', '?')}  |  "
            f"Date: {response.headers.get('X-File-Date', '?')}  |  "
            f"Rows: {response.headers.get('X-Rows', '?')}"
        )
        tk.Label(self.window, text=header,
                 font=("Arial", 11, "bold"), anchor="w").pack(fill="x", padx=10, pady=6)
 
        # Body — show first ~5000 chars of CSV
        text_box = scrolledtext.ScrolledText(
            self.window, font=("Consolas", 10), wrap="none",
        )
        text_box.pack(fill="both", expand=True, padx=10, pady=4)
        preview = response.text[:5000]
        if len(response.text) > 5000:
            preview += "\n\n... (truncated; use Save to get full file) ..."
        text_box.insert("1.0", preview)
        text_box.configure(state="disabled")
 
        # Save button
        self._content = response.content
        self._suggested_name = f"{response.headers.get('X-Dataset', 'data')}_" \
                               f"{response.headers.get('X-File-Date', 'latest')}.csv"
        tk.Button(self.window, text="Save full file…",
                  command=self._save).pack(pady=6)
 
    def _save(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=self._suggested_name,
        )
        if path:
            with open(path, "wb") as f:
                f.write(self._content)
 
    def alive(self) -> bool:
        try:
            return bool(self.window.winfo_exists())
        except tk.TclError:
            return False
 
    def destroy(self):
        try:
            self.window.destroy()
        except tk.TclError:
            pass
