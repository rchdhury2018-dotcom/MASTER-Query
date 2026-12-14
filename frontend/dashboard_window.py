"""Dashboard setup window — search + dynamic result panel."""
import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk # Install pillow
from answer_window import AnswerWindow
import psycopg
import os
from pathlib import Path
from dotenv import load_dotenv
from auto_complete import DescriptionAutocomplete
DB_URL = os.getenv("DATABASE_URL")
BACKEND_URL = "http://localhost:8000"
with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur: # Extracts dataset descriptions from aviation_metadata db
    cur.execute("SELECT description FROM datasets")
    dataset_descriptions = [row[0] for row in cur.fetchall()]

class DashboardWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.answer_window = None
        self.placeholder = None
        self.return_toggle = False
        root.title("MASTER • Query")
        root.geometry("900x600")
        image_path = Path(__file__).parent / "Images" / "app_icon.png"
        self.app_icon = ImageTk.PhotoImage(
            Image.open(image_path).resize((300, 200))
        )
        root.iconphoto(True, self.app_icon)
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
        
        self.popup = tk.Toplevel(self.root) # This is for the popup dropdown search filter
        self.popup.withdraw()
        self.popup.overrideredirect(True)
        self.dropdown_frame = tk.Frame(self.popup)

        entry_frame = tk.Frame(search_frame)
        entry_frame.pack(side="left", fill="x", expand=True)
        
        self.query_var = tk.StringVar()

        self.entry = tk.Entry(
            entry_frame,
            textvariable=self.query_var,
            font=("Arial", 12),
            width=60,
        )
        
        self.entry.pack(fill="x")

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
        
        self.entry.bind("<KeyRelease>", self.filter_items) # When a key is released, the filter items will be displayed
        
        self.entry.bind("<Down>", self.focus_dropdown)
        
        
        self.dropdown = tk.Listbox(self.dropdown_frame, height=6)
        scrollbar = tk.Scrollbar(
            self.dropdown_frame,
            orient="vertical",
            command=self.dropdown.yview
        )

        self.dropdown.config(
            yscrollcommand=scrollbar.set
        )

        self.dropdown.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.dropdown_frame.pack(fill="both", expand=True)
        
        self.dropdown.bind("<Down>", self.navigate_down) # This helps navigate up and down the dropdown search filter
        self.dropdown.bind("<Up>", self.navigate_up)
        self.dropdown.bind("<Return>", self.select_item) 
        self.entry.bind("<Return>", self._submit) # This is for the enter button
        self.dropdown.bind("<Button-1>", self.select_item) # This is for the one click button
        self.autocompleter = DescriptionAutocomplete()
        for desc in dataset_descriptions:
            self.autocompleter.add_description(desc) # This adds the descriptions to the search filter list


        tk.Button(
            search_frame,
            text="Search",
            command=self._submit
        ).pack(side="right", padx=10)
        tk.Button(
            search_frame,
            text="Clear",
            command=self._clear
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

    def filter_items(self, event=None):
        """Filter the dropdown based on what the user types."""

        text = self.query_var.get().strip().lower()

        # Hide dropdown if nothing is typed
        if text == "" or text == self.placeholder.lower():
            self.hide_dropdown()
            return

        
        
        # Remove old results
        self.dropdown.delete(0, tk.END)

        # Find matching items
        matches = self.autocompleter.search(text)

        # Hide dropdown if no matches
        if not matches:
            self.hide_dropdown()
            return

        # Insert matches into the dropdown
        for item in matches:
            self.dropdown.insert(tk.END, item)

       # Position popup directly under the Entry field
        self.popup.update_idletasks()

        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height()
        width = self.entry.winfo_width()

        self.popup.geometry(f"{width}x150+{x}+{y}")

        # Show dropdown
        self.dropdown.pack(fill="both", expand=True)
        self.popup.deiconify()
        self.popup.lift()
        #self.dropdown.pack(fill="x", pady=(0, 5)) # fill="x" means the element will stretch horizontally to match width of it parent containor

    def navigate_down(self, event=None):
        """Move selection down in the dropdown."""

        if self.dropdown.size() == 0:
            return "break"

        current = self.dropdown.curselection()

        if current:
            index = min(current[0] + 1, self.dropdown.size() - 1)
        else:
            index = 0

        self.dropdown.selection_clear(0, tk.END)
        self.dropdown.selection_set(index)
        self.dropdown.activate(index)

        return "break"


    def navigate_up(self, event=None):
        """Move selection up in the dropdown."""

        if self.dropdown.size() == 0:
            return "break"

        current = self.dropdown.curselection()

        if current:
            index = max(current[0] - 1, 0)
        else:
            index = 0

        self.dropdown.selection_clear(0, tk.END)
        self.dropdown.selection_set(index)
        self.dropdown.activate(index)

        return "break"

    
    def hide_dropdown(self):
        """Hide the dropdown."""
        self.dropdown.pack_forget()
        self.popup.withdraw()

    def focus_dropdown(self, event=None):
        """Move keyboard focus to the dropdown."""

        if self.dropdown.size() > 0:
            self.dropdown.focus_set()
            self.dropdown.selection_clear(0, tk.END)
            self.dropdown.selection_set(0)
            self.dropdown.activate(0)

        # Prevent the Entry from handling the Down key
        return "break"


    def select_item(self, event=None):
        """Copy the selected item into the Entry."""

        if not self.dropdown.curselection():
            return

        value = self.dropdown.get(self.dropdown.curselection())
        
        # Put selected value into the Entry
        self.query_var.set(value)

        # Return focus to Entry
        self.entry.focus_set()

        

    # ================ CLEAR =================== 
    def _clear(self, event=None):
      self.entry.delete(0, tk.END)
      #self.entry.insert(0, self.placeholder)
      #self.entry.event_generate("<FocusIn>")
      #self.entry.event_generate("<FocusOut>")  
      # Remove old results
      self.dropdown.delete(0, tk.END)
      self.hide_dropdown()

    
    # ================= SUBMIT QUERY =================
    def _submit(self, event=None):
        query = self.query_var.get().strip()

        if not query or (query == self.placeholder):
            messagebox.showwarning("Empty query", "Type a query first.")
            return
        self.hide_dropdown()
        self._show_loading()

        try:
            resp = requests.get(
                f"{BACKEND_URL}/query",
                params={"q": query},
                timeout=(10, 120)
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
        for w in self.main_panel.winfo_children(): # This destroys main panel children widgets
            w.destroy()

        # Create answer view inside panel
        self.answer_window = AnswerWindow(self.main_panel)
        self.answer_window.display(resp)
        self.answer_window.pack(fill="both", expand=True)
        self._clear()
        