# gui.py

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import webbrowser # For opening links like GitHub
from config import *
from stats import StatTracker
from settings import load_settings, save_settings, DEFAULT_SETTINGS # Import settings handler
import database # Import our new database module

class StatTrackerGUI:
    def __init__(self, master):
        self.master = master
        master.title(WINDOW_TITLE)
        master.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        master.minsize(500, 400) # Allow resizing, but set a minimum size
        master.configure(bg=BG_PRIMARY)

        # Main window will use grid for dynamic resizing
        self.master.grid_rowconfigure(1, weight=1) # Row for notebook expands
        self.master.grid_columnconfigure(0, weight=1) # Column for everything expands

        # Load initial settings
        self.settings = load_settings()
        # Initialize StatTracker with loaded API keys
        self.stat_tracker = StatTracker(api_keys=self.settings.get("api_keys", {}))

        # Store references to all tab frames, keyed by their title, for dynamic management
        self.tab_frames = {}
        # Store references to all entry widgets, keyed by tab title, for easy access
        self.entry_widgets = {}
        # Store references to display widgets (Text widgets)
        self.display_widgets = {}

        # Dictionary to hold listboxes for favorites/history for each game
        self.favorites_history_listboxes = {}

        # Store last fetched stats for Fortnite to allow platform filtering without re-fetching
        self.last_fortnite_stats = {}
        self.last_fortnite_player_id = "" # Used for adding to favorites/history
        self.last_fortnite_player_display_name = ""

        self.last_cr_player_tag = ""
        self.last_cr_player_display_name = ""

        self.last_coc_player_tag = ""
        self.last_coc_player_display_name = ""

        self.last_mc_server_address = ""
        self.last_mc_server_display_name = ""

        self._create_styles()
        self._load_and_create_main_widgets()

    def _create_styles(self):
        """Configures custom styles for ttk widgets to match the theme."""
        style = ttk.Style()
        style.theme_use('clam')

        style.configure("TNotebook", background=BG_PRIMARY, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_SECONDARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE), padding=[15, 8])
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT_BLUE), ("active", BUTTON_HOVER_BG)],
                  foreground=[("selected", TEXT_LIGHT), ("active", TEXT_LIGHT)])

        style.configure("TFrame", background=BG_SECONDARY)
        style.configure("TLabel", background=BG_SECONDARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE))
        style.configure("Header.TLabel", background=BG_PRIMARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, HEADER_FONT_SIZE, 'bold'))
        style.configure("SubHeader.TLabel", background=BG_SECONDARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, SUBHEADER_FONT_SIZE, 'bold'))

        style.configure("TButton", background=ACCENT_BLUE, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE, 'bold'), borderwidth=0, relief="flat",
                        padding=[15, 8])
        style.map("TButton",
                  background=[("active", BUTTON_HOVER_BG)])

        # Settings window styles
        style.configure("Settings.TFrame", background=BG_PRIMARY)
        style.configure("Settings.TLabel", background=BG_PRIMARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE))
        style.configure("Settings.Small.TLabel", background=BG_PRIMARY, foreground=TEXT_DARK,
                        font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE))
        style.configure("Settings.TCheckbutton", background=BG_PRIMARY, foreground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE))
        style.map("Settings.TCheckbutton", background=[("active", BG_PRIMARY)])

        # Combobox style
        style.configure("TCombobox", fieldbackground=ENTRY_BG, background=BG_PRIMARY, foreground=ENTRY_FG,
                        selectbackground=ACCENT_BLUE, selectforeground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE))
        # Ensure listbox of combobox also styled
        self.master.option_add('*TCombobox*Listbox.background', ENTRY_BG)
        self.master.option_add('*TCombobox*Listbox.foreground', ENTRY_FG)
        self.master.option_add('*TCombobox*Listbox.selectBackground', ACCENT_BLUE)
        self.master.option_add('*TCombobox*Listbox.selectForeground', TEXT_LIGHT)

        # Listbox styling for favorites/history
        style.configure("TListbox", background=ENTRY_BG, foreground=ENTRY_FG,
                        selectbackground=ACCENT_BLUE, selectforeground=TEXT_LIGHT,
                        font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE), borderwidth=0, relief="flat")
        # Direct tk.Listbox (used for favorites/history) doesn't use TListbox style directly.
        # We handle this in the widget creation.


    def _add_placeholder_text(self, entry_widget, placeholder_text):
        """Adds placeholder text functionality to an Entry widget."""
        def on_focus_in(event):
            if entry_widget.get() == placeholder_text and entry_widget.cget('fg') == str(TEXT_DARK):
                entry_widget.delete(0, tk.END)
                entry_widget.config(fg=ENTRY_FG)

        def on_focus_out(event):
            if not entry_widget.get():
                entry_widget.insert(0, placeholder_text)
                entry_widget.config(fg=TEXT_DARK)

        entry_widget.insert(0, placeholder_text)
        entry_widget.config(fg=TEXT_DARK)
        entry_widget.bind("<FocusIn>", on_focus_in)
        entry_widget.bind("<FocusOut>", on_focus_out)

    def _load_and_create_main_widgets(self):
        """Loads settings and then creates the main GUI widgets based on them."""
        # Header, Settings, and About buttons container
        top_bar_frame = ttk.Frame(self.master, style="TFrame")
        top_bar_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 0))
        top_bar_frame.grid_columnconfigure(0, weight=1) # Title takes priority
        top_bar_frame.grid_columnconfigure(1, weight=0) # Buttons don't expand
        top_bar_frame.grid_columnconfigure(2, weight=0)
        top_bar_frame.grid_columnconfigure(3, weight=0) # Added for Contact button

        ttk.Label(top_bar_frame, text=WINDOW_TITLE, style="Header.TLabel",
                  background=BG_PRIMARY, foreground=TEXT_LIGHT).grid(row=0, column=0, padx=10, pady=5, sticky="w")

        settings_button = ttk.Button(top_bar_frame, text="Settings", command=self._create_settings_window, style="TButton")
        settings_button.grid(row=0, column=1, padx=5, pady=5, sticky="e")

        about_button = ttk.Button(top_bar_frame, text="About", command=self._create_about_window, style="TButton")
        about_button.grid(row=0, column=2, padx=5, pady=5, sticky="e")

        contact_button = ttk.Button(top_bar_frame, text="Contact", command=self._create_contact_window, style="TButton")
        contact_button.grid(row=0, column=3, padx=5, pady=5, sticky="e")

        # Notebook for game tabs
        self.notebook = ttk.Notebook(self.master)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=20, pady=10) # Notebook expands with window

        # Status/Loading bar at the bottom
        self.status_label = ttk.Label(self.master, text="Ready", relief=tk.FLAT, anchor=tk.W,
                                     background=BG_PRIMARY, foreground=TEXT_LIGHT,
                                     font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE))
        self.status_label.grid(row=2, column=0, sticky="ew") # Status bar expands horizontally

        self._build_tabs() # Build tabs based on loaded settings

    def _build_tabs(self):
        """Builds or rebuilds the tabs in the notebook based on current settings."""
        # Store currently selected tab to re-select after rebuilding
        current_tab_name = None
        if self.notebook.tabs():
            current_tab_index = self.notebook.index(self.notebook.select())
            current_tab_name = self.notebook.tab(current_tab_index, "text").strip()


        # Clear existing tabs
        for tab_id in self.notebook.tabs():
            self.notebook.forget(tab_id)

        # --- Tab Content Creation (once) ---
        # Ensure all tab frames and their widgets are created once.
        # This prevents recreating widgets every time settings are applied,
        # which can cause issues with Entry widgets etc.
        if not self.tab_frames: # Only create frames and widgets once
            self.tab_frames = {
                "Fortnite Stats": ttk.Frame(self.notebook, style="TFrame"),
                "Clash Royale Stats": ttk.Frame(self.notebook, style="TFrame"),
                "Clash of Clans Stats": ttk.Frame(self.notebook, style="TFrame"),
                "Minecraft Server": ttk.Frame(self.notebook, style="TFrame")
            }
            self._create_fortnite_tab(self.tab_frames["Fortnite Stats"])
            self._create_clash_royale_tab(self.tab_frames["Clash Royale Stats"])
            self._create_clash_of_clans_tab(self.tab_frames["Clash of Clans Stats"])
            self._create_minecraft_tab(self.tab_frames["Minecraft Server"])

        # --- Add tabs to notebook based on settings ---
        re_select_index = 0
        for i, tab_title in enumerate(self.settings["tab_order"]):
            if self.settings["enabled_tabs"].get(tab_title, False):
                self.notebook.add(self.tab_frames[tab_title], text=f" {tab_title} ")
                # Update favorites/history for player-based tabs
                # Re-select the previously active tab, or the first available one
                if tab_title == current_tab_name:
                    re_select_index = i # Store index to re-select
                # Refresh Faves/History for all enabled tabs when they are built
                if tab_title in ["Fortnite Stats", "Clash Royale Stats", "Clash of Clans Stats", "Minecraft Server"]:
                    self.refresh_favorites_history(tab_title)
        
        # Re-select the previously active tab, or the first available one
        if self.notebook.tabs():
            try:
                self.notebook.select(re_select_index)
            except tk.TclError: # If previous tab was disabled/removed, select first available
                self.notebook.select(0)


    def _create_player_search_section(self, parent_frame, game_name, entry_label_text, entry_placeholder, search_command, add_to_favorites_command=None, platform_combobox_frame=None):
        """Helper to create common player/server search input layout."""
        input_frame = ttk.Frame(parent_frame, style="TFrame", padding="15")
        input_frame.grid(row=0, column=0, pady=(15, 5), padx=15, sticky="ew")
        input_frame.grid_columnconfigure(1, weight=1) # Entry widget expands

        # Entry row
        ttk.Label(input_frame, text=entry_label_text, style="TLabel").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        entry_widget = tk.Entry(input_frame, width=40, bg=ENTRY_BG, fg=ENTRY_FG,
                                font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE), bd=0, relief=tk.FLAT,
                                insertbackground=ACCENT_BLUE, highlightbackground=BG_PRIMARY, highlightcolor=ACCENT_BLUE, highlightthickness=1)
        entry_widget.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self._add_placeholder_text(entry_widget, entry_placeholder)
        entry_widget.bind("<Return>", lambda event: search_command())
        self.entry_widgets[game_name] = entry_widget

        current_row = 1 # Start next element on row 1

        # Instructions/Notes section (game-specific)
        if game_name == "Fortnite Stats":
            ttk.Label(input_frame, text="Uses fortnite-api.com. Enter your Epic Games username (PC/Console linked).", style="Settings.Small.TLabel",
                  wraplength=400, justify=tk.LEFT).grid(row=current_row, column=0, columnspan=2, padx=5, pady=(5,0), sticky="w")
            current_row += 1
            # Fortnite Platform Selection for display filtering
            platform_combobox_frame.grid(row=current_row, column=0, columnspan=2, sticky="ew", padx=5, pady=(5,5))
            current_row += 1
        elif game_name == "Minecraft Server":
            ttk.Label(input_frame, text="Enter the IP address or domain name of the Minecraft server.", style="Settings.Small.TLabel",
                  wraplength=400, justify=tk.LEFT).grid(row=current_row, column=0, columnspan=2, padx=5, pady=(5,10), sticky="w")
            current_row +=1
        else: # Clash Royale & Clash of Clans
            ttk.Label(input_frame, text="Why a Player Tag? Player names are not unique and can be changed. The Player Tag is your unique ID.", style="Settings.Small.TLabel",
                      wraplength=400, justify=tk.LEFT).grid(row=current_row, column=0, columnspan=2, padx=5, pady=(0,5), sticky="w")
            current_row += 1
            ttk.Label(input_frame, text="How to find your Player Tag:", style="TLabel",
                      font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE, 'bold'), foreground=TEXT_LIGHT, background=BG_SECONDARY).grid(row=current_row, column=0, columnspan=2, padx=5, pady=(5,0), sticky="w")
            current_row += 1
            ttk.Label(input_frame, text=f"1. Open {game_name.replace(' Stats', '')}.\n2. Tap your username in the top-left corner.\n3. Your Player Tag ({entry_placeholder}) is located below your name. Tap it to copy!",
                      style="Settings.Small.TLabel", justify=tk.LEFT).grid(row=current_row, column=0, columnspan=2, padx=5, pady=(0,10), sticky="w")
            current_row += 1

        # Search and Favorite buttons
        button_frame = ttk.Frame(input_frame, style="TFrame")
        button_frame.grid(row=current_row, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        button_frame.grid_columnconfigure(0, weight=1) # Search button takes left space
        if add_to_favorites_command:
            button_frame.grid_columnconfigure(1, weight=1) # Favorite button takes right space

        ttk.Button(button_frame, text=f"Search {game_name.replace(' Stats', '')} Stats",
                                   command=search_command, style="TButton").grid(row=0, column=0, padx=2, sticky="w")
        if add_to_favorites_command:
            add_fav_button = ttk.Button(button_frame, text="Add to Favorites", command=add_to_favorites_command, style="TButton")
            add_fav_button.grid(row=0, column=1, padx=2, sticky="e")
        

    def _create_fortnite_tab(self, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=0) # Input frame fixed height
        parent_frame.grid_rowconfigure(1, weight=1) # Main content area for stats expands
        parent_frame.grid_columnconfigure(0, weight=1) # Main content area for stats expands

        # Fortnite Platform Selection for display filtering
        platform_combobox_frame = ttk.Frame(parent_frame, style="TFrame")
        platform_combobox_frame.grid_columnconfigure(0, weight=0)
        platform_combobox_frame.grid_columnconfigure(1, weight=1) # Combobox expands
        
        ttk.Label(platform_combobox_frame, text="Display Platform Stats:", style="TLabel",
                  font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE), foreground=TEXT_DARK).grid(row=0, column=0, padx=5, sticky="w")
        
        self.fortnite_platform_var = tk.StringVar(value="Overall") # Default
        platforms = ["Overall", "KeyboardMouse", "Gamepad", "Touch"]
        self.fortnite_platform_combobox = ttk.Combobox(platform_combobox_frame, textvariable=self.fortnite_platform_var,
                                                       values=platforms, state="readonly",
                                                       font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE), style="TCombobox")
        self.fortnite_platform_combobox.grid(row=0, column=1, padx=5, sticky="ew")
        self.fortnite_platform_combobox.bind("<<ComboboxSelected>>", lambda event: self._update_fortnite_gui(self.last_fortnite_stats))


        # Input Section
        self._create_player_search_section(
            parent_frame, "Fortnite Stats", "Fortnite Username:", "e.g., Ninja",
            self.search_fortnite_stats,
            add_to_favorites_command=lambda: self._add_to_favorites("Fortnite Stats", self.last_fortnite_player_id, self.last_fortnite_player_display_name),
            platform_combobox_frame=platform_combobox_frame
        )

        # Main content frame (stats display + favorites/history)
        main_content_frame = ttk.Frame(parent_frame, style="TFrame")
        main_content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5,15)) # pady to adjust spacing
        main_content_frame.grid_columnconfigure(0, weight=1) # Stats display expands
        main_content_frame.grid_columnconfigure(1, weight=0) # Sidebar fixed width
        main_content_frame.grid_rowconfigure(0, weight=1)


        # Stats Display Section
        display_frame = ttk.Frame(main_content_frame, style="TFrame", relief=tk.SOLID, borderwidth=1, padding=5)
        display_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10)) # Occupy left side

        self.display_widgets["Fortnite Stats"] = tk.Text(display_frame, wrap=tk.WORD, state="disabled",
                                              bg=ENTRY_BG, fg=TEXT_LIGHT, # Changed to ENTRY_BG for darker feel
                                              font=(FONT_FAMILY_MONO, MONO_FONT_SIZE), bd=0, relief=tk.FLAT,
                                              insertbackground=ACCENT_BLUE)
        self.display_widgets["Fortnite Stats"].pack(side=tk.LEFT, expand=True, fill="both")

        scrollbar = ttk.Scrollbar(display_frame, command=self.display_widgets["Fortnite Stats"].yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.display_widgets["Fortnite Stats"]['yscrollcommand'] = scrollbar.set

        self.display_widgets["Fortnite Stats"].tag_configure('key', foreground=ACCENT_BLUE, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        self.display_widgets["Fortnite Stats"].tag_configure('value', foreground=TEXT_LIGHT)
        self.display_widgets["Fortnite Stats"].tag_configure('error', foreground=ACCENT_RED, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        
        # Favorites & History Sidebar
        self._create_favorites_history_sidebar(main_content_frame, "Fortnite Stats")


    def _create_clash_royale_tab(self, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=0)
        parent_frame.grid_rowconfigure(1, weight=1)
        parent_frame.grid_columnconfigure(0, weight=1)

        # Input Section
        self._create_player_search_section(
            parent_frame, "Clash Royale Stats", "Clash Royale Player Tag:", "e.g., #2LPCQ2L9",
            self.search_clash_royale_stats,
            add_to_favorites_command=lambda: self._add_to_favorites("Clash Royale Stats", self.last_cr_player_tag, self.last_cr_player_display_name)
        )

        # Main content frame (stats display + favorites/history)
        main_content_frame = ttk.Frame(parent_frame, style="TFrame")
        main_content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5,15))
        main_content_frame.grid_columnconfigure(0, weight=1)
        main_content_frame.grid_columnconfigure(1, weight=0) # Sidebar should not expand
        main_content_frame.grid_rowconfigure(0, weight=1)

        # Stats Display Section
        display_frame = ttk.Frame(main_content_frame, style="TFrame", relief=tk.SOLID, borderwidth=1, padding=5)
        display_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10))

        self.display_widgets["Clash Royale Stats"] = tk.Text(display_frame, wrap=tk.WORD, state="disabled",
                                         bg=ENTRY_BG, fg=TEXT_LIGHT,
                                         font=(FONT_FAMILY_MONO, MONO_FONT_SIZE), bd=0, relief=tk.FLAT,
                                         insertbackground=ACCENT_BLUE)
        self.display_widgets["Clash Royale Stats"].pack(side=tk.LEFT, expand=True, fill="both")

        scrollbar = ttk.Scrollbar(display_frame, command=self.display_widgets["Clash Royale Stats"].yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.display_widgets["Clash Royale Stats"]['yscrollcommand'] = scrollbar.set

        self.display_widgets["Clash Royale Stats"].tag_configure('key', foreground=ACCENT_BLUE, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        self.display_widgets["Clash Royale Stats"].tag_configure('value', foreground=TEXT_LIGHT)
        self.display_widgets["Clash Royale Stats"].tag_configure('error', foreground=ACCENT_RED, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        
        # Favorites & History Sidebar
        self._create_favorites_history_sidebar(main_content_frame, "Clash Royale Stats")


    def _create_clash_of_clans_tab(self, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=0)
        parent_frame.grid_rowconfigure(1, weight=1)
        parent_frame.grid_columnconfigure(0, weight=1)

        # Input Section
        self._create_player_search_section(
            parent_frame, "Clash of Clans Stats", "Clash of Clans Player Tag:", "e.g., #P0L0VYLGC",
            self.search_clash_of_clans_stats,
            add_to_favorites_command=lambda: self._add_to_favorites("Clash of Clans Stats", self.last_coc_player_tag, self.last_coc_player_display_name)
        )

        # Main content frame (stats display + favorites/history)
        main_content_frame = ttk.Frame(parent_frame, style="TFrame")
        main_content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5,15))
        main_content_frame.grid_columnconfigure(0, weight=1)
        main_content_frame.grid_columnconfigure(1, weight=0)
        main_content_frame.grid_rowconfigure(0, weight=1)

        # Stats Display Section
        display_frame = ttk.Frame(main_content_frame, style="TFrame", relief=tk.SOLID, borderwidth=1, padding=5)
        display_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10))

        self.display_widgets["Clash of Clans Stats"] = tk.Text(display_frame, wrap=tk.WORD, state="disabled",
                                         bg=ENTRY_BG, fg=TEXT_LIGHT,
                                         font=(FONT_FAMILY_MONO, MONO_FONT_SIZE), bd=0, relief=tk.FLAT,
                                         insertbackground=ACCENT_BLUE)
        self.display_widgets["Clash of Clans Stats"].pack(side=tk.LEFT, expand=True, fill="both")

        scrollbar = ttk.Scrollbar(display_frame, command=self.display_widgets["Clash of Clans Stats"].yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.display_widgets["Clash of Clans Stats"]['yscrollcommand'] = scrollbar.set

        self.display_widgets["Clash of Clans Stats"].tag_configure('key', foreground=ACCENT_BLUE, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        self.display_widgets["Clash of Clans Stats"].tag_configure('value', foreground=TEXT_LIGHT)
        self.display_widgets["Clash of Clans Stats"].tag_configure('error', foreground=ACCENT_RED, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        
        # Favorites & History Sidebar
        self._create_favorites_history_sidebar(main_content_frame, "Clash of Clans Stats")

    def _create_minecraft_tab(self, parent_frame):
        """Creates widgets for the Minecraft Server status tab."""
        parent_frame.grid_rowconfigure(0, weight=0)
        parent_frame.grid_rowconfigure(1, weight=1)
        parent_frame.grid_columnconfigure(0, weight=1)

        # Input Section
        self._create_player_search_section(
            parent_frame, "Minecraft Server", "Minecraft Server Address:", "e.g., mc.hypixel.net or 192.168.1.1",
            self.search_minecraft_stats,
            add_to_favorites_command=lambda: self._add_to_favorites("Minecraft Server", self.last_mc_server_address, self.last_mc_server_display_name)
        )

        # Stats Display Section
        main_content_frame = ttk.Frame(parent_frame, style="TFrame")
        main_content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5,15))
        main_content_frame.grid_columnconfigure(0, weight=1)
        main_content_frame.grid_columnconfigure(1, weight=0)
        main_content_frame.grid_rowconfigure(0, weight=1)

        display_frame = ttk.Frame(main_content_frame, style="TFrame", relief=tk.SOLID, borderwidth=1, padding=5)
        display_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10))

        self.display_widgets["Minecraft Server"] = tk.Text(display_frame, wrap=tk.WORD, state="disabled",
                                              bg=ENTRY_BG, fg=TEXT_LIGHT,
                                              font=(FONT_FAMILY_MONO, MONO_FONT_SIZE), bd=0, relief=tk.FLAT,
                                              insertbackground=ACCENT_BLUE)
        self.display_widgets["Minecraft Server"].pack(side=tk.LEFT, expand=True, fill="both")

        scrollbar = ttk.Scrollbar(display_frame, command=self.display_widgets["Minecraft Server"].yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.display_widgets["Minecraft Server"]['yscrollcommand'] = scrollbar.set

        self.display_widgets["Minecraft Server"].tag_configure('key', foreground=ACCENT_BLUE, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))
        self.display_widgets["Minecraft Server"].tag_configure('value', foreground=TEXT_LIGHT)
        self.display_widgets["Minecraft Server"].tag_configure('error', foreground=ACCENT_RED, font=(FONT_FAMILY_MONO, MONO_FONT_SIZE, 'bold'))

        # Favorites & History Sidebar
        self._create_favorites_history_sidebar(main_content_frame, "Minecraft Server")


    def _create_favorites_history_sidebar(self, parent_frame, game_name):
        """Creates the sidebar for favorites and history for a given game tab."""
        sidebar_frame = ttk.Frame(parent_frame, style="TFrame", width=220) # Slightly wider sidebar
        sidebar_frame.grid(row=0, column=1, sticky="nsew", padx=(10,0))
        sidebar_frame.grid_propagate(False) # Don't shrink/grow with content

        sidebar_frame.grid_columnconfigure(0, weight=1) # Allow content to expand within sidebar
        
        current_row = 0

        # Favorites
        ttk.Label(sidebar_frame, text="Favorites", style="SubHeader.TLabel",
                  background=BG_SECONDARY, foreground=TEXT_LIGHT).grid(row=current_row, column=0, padx=5, pady=(5,2), sticky="ew")
        current_row += 1

        favorites_listbox = tk.Listbox(sidebar_frame, bg=ENTRY_BG, fg=TEXT_LIGHT, selectbackground=ACCENT_BLUE,
                                        selectforeground=TEXT_LIGHT, font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE),
                                        height=5, exportselection=False, borderwidth=0, relief="flat", highlightbackground=BG_SECONDARY, highlightcolor=ACCENT_BLUE, highlightthickness=1)
        favorites_listbox.grid(row=current_row, column=0, padx=5, pady=(0,5), sticky="nsew")
        favorites_listbox.bind("<Double-1>", lambda event: self._load_from_listbox(game_name, favorites_listbox))
        self.favorites_history_listboxes[f"{game_name}_favorites"] = favorites_listbox
        current_row += 1

        fav_buttons_frame = ttk.Frame(sidebar_frame, style="TFrame")
        fav_buttons_frame.grid(row=current_row, column=0, sticky="ew")
        fav_buttons_frame.grid_columnconfigure(0, weight=1)
        fav_buttons_frame.grid_columnconfigure(1, weight=1)
        ttk.Button(fav_buttons_frame, text="Load", style="TButton",
                   command=lambda: self._load_from_listbox(game_name, favorites_listbox)).grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        ttk.Button(fav_buttons_frame, text="Remove", style="TButton",
                   command=lambda: self._remove_favorite_from_listbox(game_name, favorites_listbox)).grid(row=0, column=1, padx=2, pady=2, sticky="ew")
        current_row += 1
        sidebar_frame.grid_rowconfigure(current_row-2, weight=1) # Allow favorites listbox to expand

        # History
        ttk.Label(sidebar_frame, text="Recently Viewed", style="SubHeader.TLabel",
                  background=BG_SECONDARY, foreground=TEXT_LIGHT).grid(row=current_row, column=0, padx=5, pady=(10,2), sticky="ew")
        current_row += 1

        history_listbox = tk.Listbox(sidebar_frame, bg=ENTRY_BG, fg=TEXT_LIGHT, selectbackground=ACCENT_BLUE,
                                     selectforeground=TEXT_LIGHT, font=(FONT_FAMILY_PRIMARY, SMALL_FONT_SIZE),
                                     height=5, exportselection=False, borderwidth=0, relief="flat", highlightbackground=BG_SECONDARY, highlightcolor=ACCENT_BLUE, highlightthickness=1)
        history_listbox.grid(row=current_row, column=0, padx=5, pady=(0,5), sticky="nsew")
        history_listbox.bind("<Double-1>", lambda event: self._load_from_listbox(game_name, history_listbox))
        self.favorites_history_listboxes[f"{game_name}_history"] = history_listbox
        current_row += 1
        sidebar_frame.grid_rowconfigure(current_row-1, weight=1) # Allow history listbox to expand

        hist_buttons_frame = ttk.Frame(sidebar_frame, style="TFrame")
        hist_buttons_frame.grid(row=current_row, column=0, sticky="ew")
        hist_buttons_frame.grid_columnconfigure(0, weight=1)
        hist_buttons_frame.grid_columnconfigure(1, weight=1)
        ttk.Button(hist_buttons_frame, text="Load", style="TButton",
                   command=lambda: self._load_from_listbox(game_name, history_listbox)).grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        ttk.Button(hist_buttons_frame, text="Clear", style="TButton",
                   command=lambda: self._clear_history_for_game(game_name)).grid(row=0, column=1, padx=2, pady=2, sticky="ew")
        current_row += 1

    def refresh_favorites_history(self, game_name):
        """Refreshes the favorites and history listboxes for a given game."""
        # This function is called frequently, so ensure listboxes exist for the tab
        
        favorites_listbox = self.favorites_history_listboxes.get(f"{game_name}_favorites")
        if favorites_listbox:
            favorites_listbox.delete(0, tk.END)
            favorites = database.get_favorites(game_name=game_name)
            for fav in favorites:
                favorites_listbox.insert(tk.END, fav["player_display_name"])

        history_listbox = self.favorites_history_listboxes.get(f"{game_name}_history")
        if history_listbox:
            history_listbox.delete(0, tk.END)
            history = database.get_history(game_name=game_name)
            for hist in history:
                history_listbox.insert(tk.END, hist["player_display_name"])

    def _load_from_listbox(self, game_name, listbox):
        """Loads a selected player from a listbox into the entry field and searches."""
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("No Selection", "Please select an entry from the list.")
            return

        display_name_to_load = listbox.get(selected_indices[0])

        # Find the full player object from DB
        player_info = None
        db_list = []
        if listbox == self.favorites_history_listboxes.get(f"{game_name}_favorites"):
            db_list = database.get_favorites(game_name=game_name)
        else: # History listbox
            db_list = database.get_history(game_name=game_name)

        for p in db_list:
            if p["player_display_name"] == display_name_to_load:
                player_info = p
                break

        if player_info:
            entry_widget = self.entry_widgets.get(game_name)
            if entry_widget:
                entry_widget.delete(0, tk.END)
                entry_widget.config(fg=ENTRY_FG) # Set to normal foreground color
                entry_widget.insert(0, player_info["player_identifier"])
                # Trigger search
                if game_name == "Fortnite Stats":
                    self.search_fortnite_stats()
                elif game_name == "Clash Royale Stats":
                    self.search_clash_royale_stats()
                elif game_name == "Clash of Clans Stats":
                    self.search_clash_of_clans_stats()
                elif game_name == "Minecraft Server":
                    self.search_minecraft_stats()
        else:
            messagebox.showerror("Error", f"Could not find details for '{display_name_to_load}'. This entry might be outdated.")


    def _add_to_favorites(self, game_name, player_identifier, player_display_name):
        """Adds the currently displayed player to favorites."""
        if not player_identifier:
            messagebox.showwarning("No Player", "No valid player/server to add to favorites. Search for one first.")
            return

        if database.is_favorite(game_name, player_identifier):
            messagebox.showinfo("Already Favorited", f"'{player_display_name}' is already in your {game_name} favorites.")
            return

        if database.add_favorite(game_name, player_identifier, player_display_name):
            messagebox.showinfo("Success", f"'{player_display_name}' added to {game_name} favorites.")
            self.refresh_favorites_history(game_name)
        else:
            messagebox.showerror("Error", f"Failed to add '{player_display_name}' to favorites.")

    def _remove_favorite_from_listbox(self, game_name, listbox):
        """Removes selected player from favorites."""
        selected_index = listbox.curselection()
        if not selected_index:
            messagebox.showwarning("No Selection", "Please select a player to remove from favorites.")
            return

        display_name = listbox.get(selected_index[0])
        
        # Find identifier in DB, as display_name might not be unique in listbox
        player_info = None
        for p in database.get_favorites(game_name=game_name):
            if p["player_display_name"] == display_name:
                player_info = p
                break

        if player_info and messagebox.askyesno("Confirm Removal", f"Are you sure you want to remove '{display_name}' from favorites?"):
            database.remove_favorite(game_name, player_info["player_identifier"])
            self.refresh_favorites_history(game_name)
            messagebox.showinfo("Removed", f"'{display_name}' removed from favorites.")
        elif not player_info:
            messagebox.showerror("Error", f"Could not find identifier for '{display_name}' to remove. Please re-select or refresh.")


    def _clear_history_for_game(self, game_name):
        """Clears the search history for a specific game."""
        if messagebox.askyesno("Clear History", f"Are you sure you want to clear the {game_name} search history?"):
            database.clear_history_by_game(game_name)
            self.refresh_favorites_history(game_name)
            messagebox.showinfo("History Cleared", f"{game_name} history cleared.")


    def _create_settings_window(self):
        """Creates and manages the settings window for tab and API key management."""
        settings_win = tk.Toplevel(self.master)
        settings_win.title("Settings")
        settings_win.geometry("550x700") # Slightly larger
        settings_win.resizable(False, False)
        settings_win.configure(bg=BG_PRIMARY)
        settings_win.grab_set() # Make it modal

        frame = ttk.Frame(settings_win, style="Settings.TFrame", padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Application Settings", style="Header.TLabel",
                  background=BG_PRIMARY, foreground=TEXT_LIGHT).pack(pady=(0, 15))

        # --- Tab Order Section ---
        ttk.Label(frame, text="Tab Order and Visibility:", style="Settings.TLabel").pack(anchor="w", pady=(10, 5))

        listbox_frame = ttk.Frame(frame, style="Settings.TFrame")
        listbox_frame.pack(fill="x", pady=5)

        self.settings_tab_listbox = tk.Listbox(listbox_frame, width=30, height=len(DEFAULT_SETTINGS["tab_order"]),
                                        bg=ENTRY_BG, fg=TEXT_LIGHT, selectbackground=ACCENT_BLUE,
                                        selectforeground=TEXT_LIGHT, font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE),
                                        borderwidth=0, relief="flat", highlightbackground=BG_PRIMARY, highlightcolor=ACCENT_BLUE, highlightthickness=1)
        self.settings_tab_listbox.pack(side="left", fill="both", expand=True)

        for item in self.settings["tab_order"]:
            self.settings_tab_listbox.insert(tk.END, item)

        listbox_scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=self.settings_tab_listbox.yview)
        listbox_scrollbar.pack(side="right", fill="y")
        self.settings_tab_listbox.config(yscrollcommand=listbox_scrollbar.set)

        order_buttons_frame = ttk.Frame(frame, style="Settings.TFrame")
        order_buttons_frame.pack(pady=5)
        ttk.Button(order_buttons_frame, text="Move Up", command=self._move_tab_up, style="TButton").grid(row=0, column=0, padx=5)
        ttk.Button(order_buttons_frame, text="Move Down", command=self._move_tab_down, style="TButton").grid(row=0, column=1, padx=5)

        # --- Enable/Disable Tabs Section ---
        ttk.Label(frame, text="Enable/Disable Specific Tabs:", style="Settings.TLabel").pack(anchor="w", pady=(15, 5))

        self.tab_enable_vars = {}
        for tab_title in DEFAULT_SETTINGS["tab_order"]:
            var = tk.BooleanVar(value=self.settings["enabled_tabs"].get(tab_title, True))
            cb = ttk.Checkbutton(frame, text=tab_title, variable=var, style="Settings.TCheckbutton")
            cb.pack(anchor="w", pady=2)
            self.tab_enable_vars[tab_title] = var

        # --- API Key Management Section ---
        ttk.Label(frame, text="API Keys:", style="Settings.TLabel").pack(anchor="w", pady=(15, 5))
        ttk.Label(frame, text="You can obtain API keys from the respective game developer portals or third-party services.", style="Settings.Small.TLabel", wraplength=450).pack(anchor="w", pady=(0, 5))

        self.api_key_entries = {}
        # Iterate through the keys defined in DEFAULT_SETTINGS to ensure all are present
        for api_key_name in DEFAULT_SETTINGS["api_keys"].keys():
            current_key_value = self.settings["api_keys"].get(api_key_name, DEFAULT_SETTINGS["api_keys"][api_key_name])
            key_frame = ttk.Frame(frame, style="Settings.TFrame")
            key_frame.pack(fill="x", pady=2)
            key_frame.grid_columnconfigure(1, weight=1)

            ttk.Label(key_frame, text=f"{api_key_name.replace('_API_KEY', '').replace('_', ' ').title()}:", style="TLabel", background=BG_PRIMARY).grid(row=0, column=0, sticky="w", padx=5)
            entry = tk.Entry(key_frame, width=30, bg=ENTRY_BG, fg=ENTRY_FG,
                             font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE), bd=0, relief=tk.FLAT,
                             insertbackground=ACCENT_BLUE, highlightbackground=BG_PRIMARY, highlightcolor=ACCENT_BLUE, highlightthickness=1)
            entry.grid(row=0, column=1, sticky="ew", padx=5)
            entry.insert(0, current_key_value)
            self.api_key_entries[api_key_name] = entry

        # --- Action Buttons ---
        action_buttons_frame = ttk.Frame(frame, style="Settings.TFrame")
        action_buttons_frame.pack(side="bottom", fill="x", pady=20)
        action_buttons_frame.columnconfigure(0, weight=1)
        action_buttons_frame.columnconfigure(1, weight=1)

        ttk.Button(action_buttons_frame, text="Apply Settings", command=lambda: self._apply_settings(settings_win), style="TButton").grid(row=0, column=0, padx=5, sticky="e")
        ttk.Button(action_buttons_frame, text="Cancel", command=settings_win.destroy, style="TButton").grid(row=0, column=1, padx=5, sticky="w")


    def _move_tab_up(self):
        """Moves the selected tab item up in the listbox."""
        selected_indices = self.settings_tab_listbox.curselection()
        if not selected_indices:
            return
        idx = selected_indices[0]
        if idx > 0:
            item = self.settings_tab_listbox.get(idx)
            self.settings_tab_listbox.delete(idx)
            self.settings_tab_listbox.insert(idx - 1, item)
            self.settings_tab_listbox.selection_set(idx - 1)

    def _move_tab_down(self):
        """Moves the selected tab item down in the listbox."""
        selected_indices = self.settings_tab_listbox.curselection()
        if not selected_indices:
            return
        idx = selected_indices[0]
        if idx < self.settings_tab_listbox.size() - 1:
            item = self.settings_tab_listbox.get(idx)
            self.settings_tab_listbox.delete(idx)
            self.settings_tab_listbox.insert(idx + 1, item)
            self.settings_tab_listbox.selection_set(idx + 1)

    def _apply_settings(self, settings_win):
        """Applies the changes from the settings window to the main GUI."""
        new_tab_order = list(self.settings_tab_listbox.get(0, tk.END))
        new_enabled_tabs = {title: var.get() for title, var in self.tab_enable_vars.items()}
        new_api_keys = {name: entry.get() for name, entry in self.api_key_entries.items()}


        self.settings["tab_order"] = new_tab_order
        self.settings["enabled_tabs"] = new_enabled_tabs
        self.settings["api_keys"] = new_api_keys
        save_settings(self.settings) # Save to file

        self.stat_tracker.update_api_keys(new_api_keys) # Update API keys in the StatTracker instance
        self._build_tabs() # Rebuild the main GUI tabs
        settings_win.destroy() # Close settings window

    def _create_about_window(self):
        """Creates and manages the About window."""
        about_win = tk.Toplevel(self.master)
        about_win.title("About")
        about_win.geometry("400x350")
        about_win.resizable(False, False)
        about_win.configure(bg=BG_PRIMARY)
        about_win.grab_set()

        frame = ttk.Frame(about_win, style="Settings.TFrame", padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text=WINDOW_TITLE, style="Header.TLabel",
                  background=BG_PRIMARY, foreground=TEXT_LIGHT).pack(pady=(0, 10))

        ttk.Label(frame, text="Version: 1.0", style="Settings.TLabel").pack(anchor="center")
        ttk.Label(frame, text="Developed by BugzNBlush", style="Settings.TLabel").pack(anchor="center")

        ttk.Label(frame, text="\nAPI Sources:", style="Settings.TLabel",
                  font=(FONT_FAMILY_PRIMARY, SUBHEADER_FONT_SIZE, 'bold')).pack(anchor="w", pady=(15, 5))
        ttk.Label(frame, text="- Fortnite: fortnite-api.com", style="Settings.TLabel",
                  foreground=TEXT_LIGHT).pack(anchor="w")
        ttk.Label(frame, text="- Clash Royale: Supercell Official API (developer.clashroyale.com)", style="Settings.TLabel",
                  foreground=TEXT_LIGHT).pack(anchor="w")
        ttk.Label(frame, text="- Clash of Clans: Supercell Official API (developer.clashofclans.com)", style="Settings.TLabel",
                  foreground=TEXT_LIGHT).pack(anchor="w")
        ttk.Label(frame, text="- Minecraft Server: api.mcsrvstat.us", style="Settings.TLabel",
                  foreground=TEXT_LIGHT).pack(anchor="w")

        ttk.Label(frame, text="\nEnsure your API keys are correctly configured in the Settings window!",
                  style="Settings.Small.TLabel", foreground=ACCENT_RED, wraplength=350, justify=tk.CENTER).pack(pady=(15,0))

    def _create_contact_window(self):
        """Creates and manages the Contact window."""
        contact_win = tk.Toplevel(self.master)
        contact_win.title("Contact Developer")
        contact_win.geometry("350x250")
        contact_win.resizable(False, False)
        contact_win.configure(bg=BG_PRIMARY)
        contact_win.grab_set()

        frame = ttk.Frame(contact_win, style="Settings.TFrame", padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Contact Developer", style="Header.TLabel",
                  background=BG_PRIMARY, foreground=TEXT_LIGHT).pack(pady=(0, 15))

        ttk.Label(frame, text="Have questions, feedback, or found a bug?", style="Settings.TLabel", wraplength=300).pack(pady=(5, 10))

        if DEV_EMAIL and DEV_EMAIL != "your.email@example.com":
            ttk.Label(frame, text="Email:", style="Settings.TLabel", font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE, 'bold')).pack(anchor="w")
            email_label = ttk.Label(frame, text=DEV_EMAIL, style="Settings.TLabel", foreground=ACCENT_BLUE, cursor="hand2")
            email_label.pack(anchor="w", padx=10)
            email_label.bind("<Button-1>", lambda e: webbrowser.open_new_tab(f"mailto:{DEV_EMAIL}"))

        if DEV_GITHUB_URL and DEV_GITHUB_URL != "https://github.com/yourusername/yourproject":
            ttk.Label(frame, text="GitHub:", style="Settings.TLabel", font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE, 'bold')).pack(anchor="w", pady=(10,0))
            github_label = ttk.Label(frame, text="Project Repository", style="Settings.TLabel", foreground=ACCENT_BLUE, cursor="hand2")
            github_label.pack(anchor="w", padx=10)
            github_label.bind("<Button-1>", lambda e: webbrowser.open_new_tab(DEV_GITHUB_URL))
            
        if DEV_WEBSITE and DEV_WEBSITE != "https://yourwebsite.com":
            ttk.Label(frame, text="Website:", style="Settings.TLabel", font=(FONT_FAMILY_PRIMARY, NORMAL_FONT_SIZE, 'bold')).pack(anchor="w", pady=(10,0))
            website_label = ttk.Label(frame, text="Developer Website", style="Settings.TLabel", foreground=ACCENT_BLUE, cursor="hand2")
            website_label.pack(anchor="w", padx=10)
            website_label.bind("<Button-1>", lambda e: webbrowser.open_new_tab(DEV_WEBSITE))


    def update_status(self, message):
        """Updates the text in the status bar."""
        self.status_label.config(text=message)

    def _display_stats(self, text_widget, stats_data, game_name=""):
        """Helper to clear and display stats in a text widget with styling."""
        text_widget.config(state="normal")
        text_widget.delete("1.0", tk.END)
        
        if "error" in stats_data:
            text_widget.insert(tk.END, f"Error: {stats_data['error']}\n", 'error')
            messagebox.showerror("API Error", stats_data['error']) # Pop-up for critical errors
        elif "status" in stats_data: # For displaying loading messages
            text_widget.insert(tk.END, f"{stats_data['status']}\n", 'value')
        else:
            # Handle Fortnite platform-specific display
            if game_name == "Fortnite Stats":
                platform_choice = self.fortnite_platform_var.get()
                
                # Display overall player info (username, account ID, level)
                text_widget.insert(tk.END, f"Username: ", 'key')
                text_widget.insert(tk.END, f"{stats_data.get('username', 'N/A')}\n", 'value')
                text_widget.insert(tk.END, f"Account Id: ", 'key')
                text_widget.insert(tk.END, f"{stats_data.get('account_id', 'N/A')}\n", 'value')
                text_widget.insert(tk.END, f"Level: ", 'key')
                text_widget.insert(tk.END, f"{stats_data.get('level', 'N/A')}\n", 'value')
                text_widget.insert(tk.END, "\n", 'value')

                if platform_choice == "Overall":
                    text_widget.insert(tk.END, f"--- Overall Stats ---\n", 'key')
                    # Iterate through the non-raw-platform stats for overall
                    for key, value in stats_data.items():
                        if key.startswith("overall_"):
                            text_widget.insert(tk.END, f"{key.replace('overall_', '').replace('_', ' ').title()}: ", 'key')
                            text_widget.insert(tk.END, f"{value}\n", 'value')
                else:
                    text_widget.insert(tk.END, f"--- {platform_choice} Stats ---\n", 'key')
                    platform_data = stats_data.get('platform_stats_raw', {}).get(platform_choice.lower())
                    if platform_data:
                        for key, value in platform_data.items():
                            text_widget.insert(tk.END, f"{key.replace('_', ' ').title()}: ", 'key')
                            text_widget.insert(tk.END, f"{value}\n", 'value')
                    else:
                        text_widget.insert(tk.END, "No stats found for this platform type.\n", 'value')

            else: # For other games, just display all key-value pairs
                for key, value in stats_data.items():
                    text_widget.insert(tk.END, f"{key.replace('_', ' ').title()}: ", 'key')
                    text_widget.insert(tk.END, f"{value}\n", 'value')
        text_widget.config(state="disabled")

    def search_fortnite_stats(self):
        """Initiates the search for Fortnite stats in a separate thread."""
        username = self.entry_widgets["Fortnite Stats"].get().strip()
        if username == "e.g., Ninja" or not username:
            messagebox.showwarning("Input Error", "Please enter a valid Fortnite username.")
            return

        self.update_status(f"Loading Fortnite stats for {username}...")
        self.entry_widgets["Fortnite Stats"].config(state="disabled")
        try: # Try to disable tab, but it might not be in the notebook if disabled via settings
            self.notebook.tab(self.tab_frames["Fortnite Stats"], state="disabled")
        except tk.TclError:
            pass
        self._display_stats(self.display_widgets["Fortnite Stats"], {"status": "Fetching data..."})

        threading.Thread(target=self._fetch_fortnite_stats_threaded, args=(username,)).start()

    def _fetch_fortnite_stats_threaded(self, username):
        """Fetches Fortnite stats and updates the GUI."""
        stats = self.stat_tracker.get_fortnite_stats(username)
        self.last_fortnite_stats = stats # Store for platform filtering
        self.last_fortnite_player_id = stats.get('account_id', username) if "error" not in stats else ""
        self.last_fortnite_player_display_name = stats.get('username', username) if "error" not in stats else ""
        
        if "error" not in stats: # Add to history only on successful fetch
            database.add_to_history("Fortnite Stats", self.last_fortnite_player_id, self.last_fortnite_player_display_name)
        self.master.after(0, self._update_fortnite_gui, stats)

    def _update_fortnite_gui(self, stats):
        """Updates the Fortnite GUI with fetched stats."""
        self._display_stats(self.display_widgets["Fortnite Stats"], stats, game_name="Fortnite Stats")
        self.update_status("Fortnite search complete." if "error" not in stats else "Fortnite search failed.")
        self.entry_widgets["Fortnite Stats"].config(state="normal")
        try: # Try to re-enable tab
            self.notebook.tab(self.tab_frames["Fortnite Stats"], state="normal")
        except tk.TclError:
            pass
        self.refresh_favorites_history("Fortnite Stats")


    def search_clash_royale_stats(self):
        """Initiates the search for Clash Royale stats in a separate thread."""
        tag = self.entry_widgets["Clash Royale Stats"].get().strip()
        if tag == "e.g., #2LPCQ2L9" or not tag:
            messagebox.showwarning("Input Error", "Please enter a valid Clash Royale player tag.")
            return

        self.update_status(f"Loading Clash Royale stats for {tag}...")
        self.entry_widgets["Clash Royale Stats"].config(state="disabled")
        try:
            self.notebook.tab(self.tab_frames["Clash Royale Stats"], state="disabled")
        except tk.TclError:
            pass
        self._display_stats(self.display_widgets["Clash Royale Stats"], {"status": "Fetching data..."})

        threading.Thread(target=self._fetch_clash_royale_stats_threaded, args=(tag,)).start()

    def _fetch_clash_royale_stats_threaded(self, tag):
        """Fetches Clash Royale stats and updates the GUI."""
        stats = self.stat_tracker.get_clash_royale_stats(tag)
        self.last_cr_player_tag = stats.get('tag', tag) if "error" not in stats else ""
        self.last_cr_player_display_name = stats.get('name', tag) if "error" not in stats else ""
        if "error" not in stats: # Add to history only on successful fetch
            database.add_to_history("Clash Royale Stats", self.last_cr_player_tag, self.last_cr_player_display_name)
        self.master.after(0, self._update_clash_royale_gui, stats)

    def _update_clash_royale_gui(self, stats):
        """Updates the Clash Royale GUI with fetched stats."""
        self._display_stats(self.display_widgets["Clash Royale Stats"], stats)
        self.update_status("Clash Royale search complete." if "error" not in stats else "Clash Royale search failed.")
        self.entry_widgets["Clash Royale Stats"].config(state="normal")
        try:
            self.notebook.tab(self.tab_frames["Clash Royale Stats"], state="normal")
        except tk.TclError:
            pass
        self.refresh_favorites_history("Clash Royale Stats")


    def search_clash_of_clans_stats(self):
        """Initiates the search for Clash of Clans stats in a separate thread."""
        tag = self.entry_widgets["Clash of Clans Stats"].get().strip()
        if tag == "e.g., #P0L0VYLGC" or not tag:
            messagebox.showwarning("Input Error", "Please enter a valid Clash of Clans player tag.")
            return

        self.update_status(f"Loading Clash of Clans stats for {tag}...")
        self.entry_widgets["Clash of Clans Stats"].config(state="disabled")
        try:
            self.notebook.tab(self.tab_frames["Clash of Clans Stats"], state="disabled")
        except tk.TclError:
            pass
        self._display_stats(self.display_widgets["Clash of Clans Stats"], {"status": "Fetching data..."})

        threading.Thread(target=self._fetch_clash_of_clans_stats_threaded, args=(tag,)).start()

    def _fetch_clash_of_clans_stats_threaded(self, tag):
        """Fetches Clash of Clans stats and updates the GUI."""
        stats = self.stat_tracker.get_clash_of_clans_stats(tag)
        self.last_coc_player_tag = stats.get('tag', tag) if "error" not in stats else ""
        self.last_coc_player_display_name = stats.get('name', tag) if "error" not in stats else ""
        if "error" not in stats: # Add to history only on successful fetch
            database.add_to_history("Clash of Clans Stats", self.last_coc_player_tag, self.last_coc_player_display_name)
        self.master.after(0, self._update_clash_of_clans_gui, stats)

    def _update_clash_of_clans_gui(self, stats):
        """Updates the Clash of Clans GUI with fetched stats."""
        self._display_stats(self.display_widgets["Clash of Clans Stats"], stats)
        self.update_status("Clash of Clans search complete." if "error" not in stats else "Clash of Clans search failed.")
        self.entry_widgets["Clash of Clans Stats"].config(state="normal")
        try:
            self.notebook.tab(self.tab_frames["Clash of Clans Stats"], state="normal")
        except tk.TclError:
            pass
        self.refresh_favorites_history("Clash of Clans Stats")

    def search_minecraft_stats(self):
        """Initiates the search for Minecraft server stats in a separate thread."""
        address = self.entry_widgets["Minecraft Server"].get().strip()
        if address == "e.g., mc.hypixel.net" or not address:
            messagebox.showwarning("Input Error", "Please enter a valid Minecraft server address.")
            return

        self.update_status(f"Checking Minecraft server {address}...")
        self.entry_widgets["Minecraft Server"].config(state="disabled")
        try:
            self.notebook.tab(self.tab_frames["Minecraft Server"], state="disabled")
        except tk.TclError:
            pass
        self._display_stats(self.display_widgets["Minecraft Server"], {"status": "Fetching data..."})

        threading.Thread(target=self._fetch_minecraft_stats_threaded, args=(address,)).start()

    def _fetch_minecraft_stats_threaded(self, address):
        """Fetches Minecraft server stats and updates the GUI."""
        stats = self.stat_tracker.get_minecraft_server_stats(address)
        self.last_mc_server_address = stats.get('server_address', address) if "error" not in stats else ""
        self.last_mc_server_display_name = stats.get('server_address', address) if "error" not in stats else ""
        if "error" not in stats: # Add to history only on successful fetch
            database.add_to_history("Minecraft Server", self.last_mc_server_address, self.last_mc_server_display_name)
        self.master.after(0, self._update_minecraft_gui, stats)

    def _update_minecraft_gui(self, stats):
        """Updates the Minecraft GUI with fetched stats."""
        self._display_stats(self.display_widgets["Minecraft Server"], stats)
        self.update_status("Minecraft server check complete." if "error" not in stats else "Minecraft server check failed.")
        self.entry_widgets["Minecraft Server"].config(state="normal")
        try:
            self.notebook.tab(self.tab_frames["Minecraft Server"], state="normal")
        except tk.TclError:
            pass
        self.refresh_favorites_history("Minecraft Server") # Refresh history (favorites not applicable)