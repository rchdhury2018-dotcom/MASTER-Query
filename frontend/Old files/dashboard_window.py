"""Dashboard setup window — accepts a query, calls backend, shows answer."""
import tkinter as tk
from tkinter import messagebox
import requests
from answer_window import AnswerWindow
 
BACKEND_URL = "http://localhost:8000"
 
class DashboardWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.answer_window: AnswerWindow | None = None
        root.geometry("600x300")
 
        tk.Label(root, text="Volanno Aviation Data Query",
                 font=("Arial", 16, "bold")).pack(pady=10)
        tk.Label(root, text="Enter your query (e.g. 'opsnet for 2024-01-15'):",
                 font=("Arial", 11)).pack(anchor="w", padx=20)
 
        self.query_var = tk.StringVar()
        tk.Entry(root, textvariable=self.query_var, font=("Arial", 12),
                 width=60).pack(padx=20, pady=8)
 
        tk.Button(root, text="Submit", font=("Arial", 12, "bold"), command=self._submit).pack(pady=10)
 
        self.status = tk.StringVar(value="Ready.")
        tk.Label(root, textvariable=self.status,
                 font=("Arial", 10), fg="gray").pack(pady=10)

    def _submit(self):
        query = self.query_var.get().strip()
        if not query:
            messagebox.showwarning("Empty query", "Type a query first.")
            return
 
        self.status.set("Sending query to backend…")
        self.root.update_idletasks()
 
        try:
            resp = requests.get(f"{BACKEND_URL}/query",
                                params={"q": query}, timeout=30)
        except requests.RequestException as e:
            self.status.set("Backend unreachable.")
            messagebox.showerror("Network error", str(e))
            return
 
        # If there is a previous answer window, delete it (per your diagram)
        if self.answer_window and self.answer_window.alive():
            self.answer_window.destroy()
            self.answer_window = None
 
        if resp.ok:
            # File exists → show in new Answer window
            self.answer_window = AnswerWindow(
                self.root, query=query, response=resp,
            )
            self.status.set(f"Returned {len(resp.content):,} bytes.")
        else:
            # File does not exist → send error
            detail = resp.json().get("detail", "Unknown error")
            messagebox.showerror("No match", detail)
            self.status.set("No match.")
