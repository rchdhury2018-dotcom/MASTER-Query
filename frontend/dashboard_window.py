"""Dashboard setup window — search + dynamic result panel."""
import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk # Install pillow
from answer_window import AnswerWindow
import os
from pathlib import Path
from dotenv import load_dotenv
BACKEND_URL = "http://localhost:8000"


class DashboardWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.answer_window = None
        self.placeholder = None
        root.title("MASTER • Query")
        root.geometry("900x600")

        # ================= HEADER =================
        header = tk.Frame(root, bg="#0f5c7a", height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="MASTER  •  Query",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#0f5c7a"
        ).pack(anchor="w", padx=20, pady=20)

        tk.Label(
            header,
            text="•",
            font=("Arial", 20, "bold"),
            fg="#E16805",
            bg="#0f5c7a"
        ).place(x=150, y=20)

        # ================= SEARCH BAR =================
        search_frame = tk.Frame(root)
        search_frame.pack(fill="x", padx=20, pady=10)

        self.query_var = tk.StringVar()

        self.entry = tk.Entry(
            search_frame,
            textvariable=self.query_var,
            font=("Arial", 12),
            width=60,
        )

        self.entry.config(fg="grey")
        self.placeholder = "Enter your query (e.g. 'opsnet for 2024')"

        def on_focus_in(event):
            if self.entry.get() == self.placeholder:
                self.entry.delete(0, tk.END)
                self.entry.config(fg="black")

        def on_focus_out(event):
            if self.entry.get() == "":
                self.entry.insert(0, self.placeholder)
                self.entry.config(fg="grey")
        

                
        self.entry.insert(0, self.placeholder)
        self.entry.bind("<FocusIn>", on_focus_in)
        self.entry.bind("<FocusOut>", on_focus_out)
        self.entry.bind("<Return>", self._submit) # This is for the enter button
        self.entry.pack(side="left", fill="x", pady=5, expand=True)

        tk.Button(
            search_frame,
            text="Search",
            command=self._submit
        ).pack(side="right", padx=10)

        # ================= MAIN PANEL =================
        self.main_panel = tk.Frame(root, bg="white", highlightthickness=1, highlightbackground="#ccc")
        self.main_panel.pack(fill="both", expand=True, padx=20, pady=20)
        self._show_empty_state()

    # ================= EMPTY STATE =================
    def _show_empty_state(self):
        for w in self.main_panel.winfo_children():
            w.destroy()

        image_path = Path(__file__).parent / "Images" / "magnifying_glass.png"
        self.icon = ImageTk.PhotoImage(
            Image.open(image_path).resize((300, 200))
        )

        # Center container: It changes with dashboard window
        center_frame = tk.Frame(self.main_panel, bg="white")
        center_frame.pack(expand=True)

        tk.Label(
            center_frame,
            image=self.icon,
            bg="white"
        ).pack(pady=(0, 20))

        tk.Label(
            center_frame,
            text="Find files, information, etc.",
            font=("Abadi ExtraLight", 12),
            fg="gray",
            bg="white"
        ).pack()

       
    
    # ================= SUBMIT QUERY =================
    def _submit(self, event=None):
        query = self.query_var.get().strip()

        if not query or (query == self.placeholder):
            messagebox.showwarning("Empty query", "Type a query first.")
            return

        self._show_loading()

        try:
            resp = requests.get(
                f"{BACKEND_URL}/query",
                params={"q": query},
                timeout=30
            )
        except requests.RequestException as e:
            messagebox.showerror("Network error", str(e))
            self._show_empty_state()
            return

        if resp.ok:
            self._show_result(resp)
        else:
            detail = resp.json().get("detail", "No match found")
            messagebox.showerror("No match", detail)
            self._show_empty_state()

    # ================= LOADING STATE =================
    def _show_loading(self):
        for w in self.main_panel.winfo_children():
            w.destroy()

        tk.Label(
            self.main_panel,
            text="Searching...",
            font=("Arial", 14),
            fg="gray",
            bg="white"
        ).pack(fill="both", expand=True)
        self.root.update_idletasks()

    # ================= RESULT STATE =================
    def _show_result(self, resp):
        for w in self.main_panel.winfo_children():
            w.destroy()

        # Create answer view inside panel
        self.answer_window = AnswerWindow(self.main_panel)
        self.answer_window.display(resp)
        self.answer_window.pack(fill="both", expand=True)