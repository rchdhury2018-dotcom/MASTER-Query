import tkinter as tk
import os
import psycopg
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image, ImageTk
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "infra" / ".env"
load_dotenv(dotenv_path=ENV_PATH)
DB_URL = os.getenv("DATABASE_URL")
with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur: # Extracts request_cache id and query from aviation_metadata db
    cur.execute("""SELECT id, raw_query  
    FROM request_cache 
    ORDER BY id DESC 
    LIMIT 1;""")
    content = cur.fetchone()
    if content is not None:
        cache_id, raw_query = content
class FeedbackSubmission:
    def __init__(self, parent, file_name):
        self.window_root = tk.Toplevel(parent)
        self.window_root.geometry("1050x150")
        self.window_root.resizable(True, False)
        self.window_root.title("Submit File Feedback")
        self.file_name = file_name
        self.submission_received = None
        image_path = Path(__file__).parent / "Images" / "app_icon.png"
        self.app_icon = ImageTk.PhotoImage(
            Image.open(image_path).resize((300, 200))
        )
        self.window_root.iconphoto(True, self.app_icon)
        #============= FRAME ==============
        feedback_frame = tk.Frame(self.window_root)
        feedback_frame.pack(fill="both", expand=True, padx=10, pady=10)
        query_desc = f"Associated Query: {raw_query}" 
        file_desc = f"Associated File: {self.file_name}"
        
        tk.Label(
            feedback_frame,
            text=query_desc
        ).pack(anchor="w")

        tk.Label(
            feedback_frame,
            text=file_desc
        ).pack(anchor="w")

        tk.Label(
            feedback_frame,
            text="Enter feedback:"
        ).pack(anchor="w")

        # =================== SUBMISSION ENTRY ==================
        feedback = tk.Entry(feedback_frame)

        feedback.pack(anchor="w", fill="x", pady=10)

        def submit_feedback():
            feedback_text = feedback.get()
            with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur:

                
                cur.execute("""INSERT INTO file_feedback_cache (request_cache_id, feedback)
                                VALUES (%s, %s)
                            """, (cache_id, feedback_text))

                self.submission_received = tk.Tk()
                self.submission_received.title("")
                self.submission_received.geometry("200x100")
                self.submission_received.resizable(False, False)
                tk.Label(
                    self.submission_received,
                    text="Submission Received!"
                ).pack(expand=True)
                self.submission_received.mainloop()

        submit_button = tk.Button(
            feedback_frame,
            text="Submit",
            command=submit_feedback
        )

        submit_button.pack(anchor="w")


        
        self.window_root.mainloop()