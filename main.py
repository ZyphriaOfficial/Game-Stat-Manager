# main.py

import tkinter as tk
from gui import StatTrackerGUI # Import the GUI class
import database # Import database to ensure it's initialized

def main():
    database.init_db() # Ensure database is initialized before starting GUI
    root = tk.Tk()
    app = StatTrackerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()