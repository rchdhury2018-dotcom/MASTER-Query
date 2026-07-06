"""Entry point — opens the dashboard window."""
import tkinter as tk
import subprocess
from dashboard_window import DashboardWindow
from fastapi_server_activator import start_backend


def main():
    root = tk.Tk()
    root.title("Volanno Aviation Data Browser")
    backend = start_backend()
    def on_close():
    # stop backend first
        backend.terminate()   # ask it to stop (SIGTERM to terminate process)
        try:
            backend.wait(timeout=5)  # give it time to shut down cleanly
        except subprocess.TimeoutExpired:
            backend.kill()    # force kill if it refuses

        root.destroy()        # close Tkinter window

    root.protocol("WM_DELETE_WINDOW", on_close) # When user closes window, the function will terminate subprocess
    DashboardWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
