# settings.py
import json
import os
# Import initial API key placeholders from config.py to populate DEFAULT_SETTINGS
from config import FORTNITE_API_KEY, CLASH_ROYALE_API_KEY, CLASH_OF_CLANS_API_KEY

SETTINGS_FILE = "app_settings.json"

# Default settings if no file exists
# These values will be used if the SETTINGS_FILE is not found or is corrupted.
# API keys are initialized to the placeholder from config.py
DEFAULT_SETTINGS = {
    # List of tab titles in their default order
    "tab_order": ["Fortnite Stats", "Clash Royale Stats", "Clash of Clans Stats", "Minecraft Server"],
    # Dictionary of tab titles to their enabled/disabled status
    "enabled_tabs": {
        "Fortnite Stats": True,
        "Clash Royale Stats": True,
        "Clash of Clans Stats": True,
        "Minecraft Server": True
    },
    # API keys for various services
    "api_keys": {
        "FORTNITE_API_KEY": FORTNITE_API_KEY, # Will pick up initial placeholder from config
        "CLASH_ROYALE_API_KEY": CLASH_ROYALE_API_KEY, # Will pick up initial placeholder from config
        "CLASH_OF_CLANS_API_KEY": CLASH_OF_CLANS_API_KEY # Will pick up initial placeholder from config
    }
}

def load_settings():
    """Loads settings from JSON file, or returns defaults if file not found or invalid."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                settings = json.load(f)
                # Merge with defaults in case new settings keys were added in an update
                merged_settings = DEFAULT_SETTINGS.copy()
                if "tab_order" in settings:
                    # Ensure all known tabs are in the loaded order, add new ones at the end
                    current_order_set = set(settings["tab_order"])
                    full_order = settings["tab_order"] + [t for t in DEFAULT_SETTINGS["tab_order"] if t not in current_order_set]
                    # Also remove any tabs no longer in DEFAULT_SETTINGS
                    merged_settings["tab_order"] = [t for t in full_order if t in DEFAULT_SETTINGS["tab_order"]]

                if "enabled_tabs" in settings:
                    # Update existing enabled_tabs while preserving newly added ones from DEFAULT_SETTINGS
                    for key, value in DEFAULT_SETTINGS["enabled_tabs"].items():
                        merged_settings["enabled_tabs"][key] = settings["enabled_tabs"].get(key, value)
                if "api_keys" in settings:
                    # Update existing api_keys while preserving newly added ones from DEFAULT_SETTINGS
                    for key, value in DEFAULT_SETTINGS["api_keys"].items():
                        merged_settings["api_keys"][key] = settings["api_keys"].get(key, value)
                return merged_settings
        except json.JSONDecodeError:
            print(f"Error reading {SETTINGS_FILE}. Using default settings.")
            return DEFAULT_SETTINGS
    return DEFAULT_SETTINGS

def save_settings(settings):
    """Saves current settings to JSON file."""
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=4)
    except IOError as e:
        print(f"Error saving settings to {SETTINGS_FILE}: {e}")
