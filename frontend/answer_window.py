"""Answer panel — displays result file + allows download."""
import tkinter as tk
from tkinter import filedialog
import requests
import psycopg
from pathlib import Path
import os
from dotenv import load_dotenv
from PIL import Image, ImageTk
from feedback_submission import FeedbackSubmission
from extension_icon_maker import get_extension_icon, hicon_to_image
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR /"infra" / ".env"
load_dotenv(dotenv_path=ENV_PATH)
DB_URL = os.getenv("DATABASE_URL")

class AnswerWindow(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")

        # ============== FRAME ======================
        self.file_frame = tk.Frame(self, bg="white")
        self.file_frame.pack(fill="x", padx=20, pady=20)
        # ================= FILE LABEL =================
        self.file_label = tk.Label(
            self.file_frame,
            text="",
            font=("Arial", 14, "bold"),
            fg="#1a1a1a",
            bg="white",
            cursor="hand2"
        )
        self.file_label.grid(row=0, column=0, sticky="w")
        self.file_label.bind("<Button-1>", self._save)

        # =================== ICON ==========================

        self.icon_label = tk.Label(self.file_frame, bg="white")
        self.icon_label.grid(row=0, column=4, sticky="e", padx=(10, 0)) 

        # ================== FEEDBACK LINK =======================

        self.link = tk.Label(
            self,
            text="Submit File Feedback",
            fg="blue",
            cursor="hand2"
        )
        self.link.pack(pady=20)
        self.link.bind("<Button-1>", self.open_submit_feedback_link)

        # ================= HINT =================
        self.hint = tk.Label(
            self.file_frame,
            text="Click file to download",
            font=("Arial", 10),
            fg="gray",
            bg="white"
        )
        self.hint.grid(row=1, column=0, sticky="w", pady=(4,0))
        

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
            # Change this to correct file type by using postgres tables. Use dataset to find
            with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur: # Extracts dataset names from aviation_metadata db
                cur.execute("SELECT s3_key FROM files WHERE s3_key LIKE %s",
                            (f"{dataset}%",) # Tuple of args
                )
                self.extension = [row[0] for row in cur.fetchall()]
                self.extension = str(self.extension)
            self.extension = self.extension.split(".")[1]
            self.extension = self.extension.strip("\']")
            # Use win32gui to get extension icon for better identification of file
            hicon = get_extension_icon(f".{self.extension.lower()}")
            icon = hicon_to_image(hicon)
            
            icon.save(".\\Images\\icon.png")

            self.icon = ImageTk.PhotoImage(Image.open(".\\Images\\icon.png").resize((32, 32)))
            
            
            
            self._filename = f"{dataset}{f".{self.extension.lower()}"}"
            
            self.file_label.config(text=self._filename)

            self.icon_label.config(image=self.icon)

            self.icon_label.image = self.icon # Prevents image from being garbage collected

            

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

    # ============== FEEDBACK SUBMISSION LINK ====================
    def open_submit_feedback_link(self, event):
        FeedbackSubmission(self.file_frame, self._filename)