# config.py

# --- Colors ---
# A refined, sleek dark theme
BG_PRIMARY = "#2C2F33"      # Deep Dark Charcoal (Main window background)
BG_SECONDARY = "#36393F"    # Slightly Lighter Dark Charcoal (Frame backgrounds, notebook background)
ACCENT_BLUE = "#7289DA"     # Muted but vibrant Blue (Buttons, active tab indicator, highlights)
ACCENT_RED = "#ED4245"      # Soft Red (Error messages, important alerts)
TEXT_LIGHT = "#FFFFFF"      # Pure White (General text, button text)
TEXT_DARK = "#99AAB5"       # Muted Gray (Placeholder text, secondary info, hints)
ENTRY_BG = "#40444B"        # Dark Gray (Lightly contrasting entry fields)
ENTRY_FG = "#FFFFFF"        # White text for entry fields
BUTTON_HOVER_BG = "#677BC4" # Slightly darker/more saturated blue for button hover

# --- Fonts ---
FONT_FAMILY_PRIMARY = "Segoe UI" # A modern, clean sans-serif font
FONT_FAMILY_MONO = "Consolas"    # Monospaced font for displaying stats data

HEADER_FONT_SIZE = 20
SUBHEADER_FONT_SIZE = 14
NORMAL_FONT_SIZE = 11
SMALL_FONT_SIZE = 9
MONO_FONT_SIZE = 10

# --- API Keys ---
# IMPORTANT: These are initial placeholder values.
# Actual API keys will be managed via the application's settings GUI and saved in app_settings.json.
# If you wish to hardcode them initially, replace the "YOUR_..._API_KEY_HERE" strings.
# For production applications, consider more secure methods for storing API keys
# like environment variables or a dedicated secrets management service.
#
# Fortnite (fortnite-api.com):
# The /v2/stats/br/v2 endpoint for basic stats often doesn't require a key,
# but providing one (using the 'X-API-Key' header) can help with rate limits.
# Register at https://fortnite-api.com/ for a key if needed.
FORTNITE_API_KEY = "YOUR_FORTNITE_API_KEY_HERE"

# Clash Royale (official Supercell API):
# Register at https://developer.clashroyale.com/ to get your key.
# Ensure your public IP address is whitelisted for the key.
CLASH_ROYALE_API_KEY = "YOUR_CLASH_ROYALE_API_KEY_HERE"

# Clash of Clans (official Supercell API):
# Register at https://developer.clashofclans.com/ to get your key.
# Ensure your public IP address is whitelisted for the key.
CLASH_OF_CLANS_API_KEY = "YOUR_CLASH_OF_CLANS_API_KEY_HERE"

# Minecraft Server Status (api.mcsrvstat.us):
# This public API typically does not require a key.
MINECRAFT_API_BASE_URL = "https://api.mcsrvstat.us/2/" # Base URL for v2 of the API

# --- Window Settings ---
WINDOW_TITLE = "Game Stat Tracker"
WINDOW_WIDTH = 900 # Slightly wider for better layout
WINDOW_HEIGHT = 700 # Slightly taller for more content space

# --- Developer Contact Info ---
DEV_EMAIL = "ZyphriaOfficial@proton.me" # Replace with your actual email
DEV_GITHUB_URL = "https://github.com/yourusername/yourproject" # Replace with your actual GitHub or project URL
DEV_WEBSITE = "https://yourwebsite.com" # Optional, replace or leave blank if not applicable
DEV_Discord = "BugzNBlush"