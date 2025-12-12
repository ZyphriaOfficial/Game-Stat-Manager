# stats.py

import requests # Library for making HTTP requests
import json     # For working with JSON data
import urllib.parse # For URL encoding player tags and server addresses

from config import MINECRAFT_API_BASE_URL

class StatTracker:
    def __init__(self, api_keys=None):
        # Initialize a requests session for better performance and connection pooling
        self.session = requests.Session()
        self.api_keys = api_keys if api_keys is not None else {} # Store API keys internally
        self._setup_api_clients()

    def _setup_api_clients(self):
        """Sets up API client headers based on the current API keys."""

        # --- Fortnite API Setup (using fortnite-api.com) ---
        self.fortnite_api_base_url = "https://fortnite-api.com/"
        self.fortnite_headers = {
            "User-Agent": "MultiGameStatTracker/1.0 (Contact: your_email@example.com)"
        }
        fortnite_key = self.api_keys.get("FORTNITE_API_KEY")
        if fortnite_key and fortnite_key != "YOUR_FORTNITE_API_KEY_HERE":
            self.fortnite_headers["X-API-Key"] = fortnite_key


        # --- Clash Royale Official API Setup ---
        self.clash_royale_api_base_url = "https://api.clashroyale.com/v1/"
        self.clash_royale_headers = {
            "Accept": "application/json",
            "User-Agent": "MultiGameStatTracker/1.0 (Contact: your_email@example.com)"
        }
        clash_royale_key = self.api_keys.get("CLASH_ROYALE_API_KEY")
        if clash_royale_key and clash_royale_key != "YOUR_CLASH_ROYALE_API_KEY_HERE":
            self.clash_royale_headers["Authorization"] = f"Bearer {clash_royale_key}"


        # --- Clash of Clans Official API Setup ---
        self.clash_of_clans_api_base_url = "https://api.clashofclans.com/v1/"
        self.clash_of_clans_headers = {
            "Accept": "application/json",
            "User-Agent": "MultiGameStatTracker/1.0 (Contact: your_email@example.com)"
        }
        clash_of_clans_key = self.api_keys.get("CLASH_OF_CLANS_API_KEY")
        if clash_of_clans_key and clash_of_clans_key != "YOUR_CLASH_OF_CLANS_API_KEY_HERE":
            self.clash_of_clans_headers["Authorization"] = f"Bearer {clash_of_clans_key}"

        # --- Minecraft Server Status Setup (using api.mcsrvstat.us) ---
        # No specific headers or API key needed for this public service.
        self.minecraft_api_base_url = MINECRAFT_API_BASE_URL

    def update_api_keys(self, new_api_keys):
        """Updates API keys and re-initializes API clients."""
        self.api_keys = new_api_keys
        self._setup_api_clients()


    def get_fortnite_stats(self, player_username):
        """
        Fetches Fortnite stats for a given player username using fortnite-api.com.
        """
        player_username = player_username.strip()
        if not player_username or player_username == "e.g., Ninja":
            return {"error": "Please enter a valid Fortnite username."}

        try:
            url = f"{self.fortnite_api_base_url}v2/stats/br/v2"
            params = {'name': player_username}

            response = self.session.get(url, headers=self.fortnite_headers, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get('status') != 200:
                error_message = data.get('error', 'Unknown error from Fortnite API.')
                return {"error": f"Fortnite API Error: {error_message}"}

            player_data = data.get('data')
            if not player_data:
                return {"error": "Fortnite player data not found or API response malformed."}

            account_info = player_data.get('account', {})
            battle_pass_info = player_data.get('battlePass', {})
            stats_overall = player_data.get('stats', {}).get('all', {}).get('overall', {})
            # Get platform specific stats if available
            platform_stats_raw = player_data.get('stats', {}).get('all', {})


            output_stats = {
                "username": account_info.get('name', player_username),
                "account_id": account_info.get('id', 'N/A'),
                "level": battle_pass_info.get('level', 'N/A'),
                # Overall Stats (directly from player_data.stats.all.overall)
                "overall_wins": stats_overall.get('wins', 'N/A'),
                "overall_top_3s": stats_overall.get('top3', 'N/A'),
                "overall_kills": stats_overall.get('kills', 'N/A'),
                "overall_k_d_ratio": stats_overall.get('kd', 'N/A'),
                "overall_matches_played": stats_overall.get('matches', 'N/A'),
                "overall_win_rate": f"{stats_overall.get('winRate', 'N/A')}%",
                "overall_minutes_played": stats_overall.get('minutesPlayed', 'N/A'),
                "overall_players_outlived": stats_overall.get('playersOutlived', 'N/A'),
                "overall_score": stats_overall.get('score', 'N/A'),
                "overall_score_per_min": stats_overall.get('scorePerMin', 'N/A'),
                "overall_score_per_match": stats_overall.get('scorePerMatch', 'N/A'),
                "overall_kills_per_min": stats_overall.get('killsPerMin', 'N/A'),
                "overall_kills_per_match": stats_overall.get('killsPerMatch', 'N/A'),
                # Raw platform data for later processing/display filtering
                "platform_stats_raw": {
                    "keyboardmouse": platform_stats_raw.get('keyboardmouse', {}).get('overall', {}),
                    "gamepad": platform_stats_raw.get('gamepad', {}).get('overall', {}),
                    "touch": platform_stats_raw.get('touch', {}).get('overall', {})
                }
            }
            return output_stats


        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            error_text = e.response.text if e.response else "No response body."
            if status_code == 400:
                try:
                    error_data = e.response.json()
                    error_message = error_data.get('error', 'Player Not Found / Bad Request.')
                except json.JSONDecodeError:
                    error_message = f"HTTP 400: {error_text}"
                return {"error": f"Fortnite API Error (400): {error_message}. Check username."}
            elif status_code == 404:
                return {"error": "Fortnite API (404): Endpoint not found or incorrect request."}
            elif status_code == 401 or status_code == 403:
                return {"error": "Fortnite API Authorization (401/403): Check API Key or permissions."}
            elif status_code == 429:
                return {"error": "Fortnite API Rate Limit Exceeded (429): Please wait before trying again."}
            else:
                return {"error": f"Fortnite API HTTP Error: {status_code} - {error_text}"}
        except requests.exceptions.ConnectionError:
            return {"error": "Fortnite API connection error. Check your internet connection."}
        except requests.exceptions.Timeout:
            return {"error": "Fortnite API request timed out after 10 seconds."}
        except json.JSONDecodeError:
            return {"error": "Fortnite API returned an unreadable response (not valid JSON)."}
        except Exception as e:
            print(f"Unhandled error fetching Fortnite stats for {player_username}: {type(e).__name__} - {e}")
            return {"error": f"An unexpected error occurred for Fortnite: {type(e).__name__} - {e}"}

    def get_clash_royale_stats(self, player_tag):
        """
        Fetches Clash Royale stats for a given player tag using the official Supercell API.
        You MUST obtain an API key from https://developer.clashroyale.com/ and whitelist your IP.
        """
        player_tag = player_tag.strip()
        if not player_tag or player_tag == "e.g., #2LPCQ2L9":
            return {"error": "Please enter a valid Clash Royale player tag (e.g., #2LPCQ2L9)."}

        clash_royale_key = self.api_keys.get("CLASH_ROYALE_API_KEY")
        if not clash_royale_key or clash_royale_key == "YOUR_CLASH_ROYALE_API_KEY_HERE":
            return {"error": "Clash Royale API Key is not configured. Please update it in Settings."}

        # Ensure tag starts with '#' if not already present
        if not player_tag.startswith('#'):
            player_tag = '#' + player_tag

        try:
            encoded_player_tag = urllib.parse.quote(player_tag)
            url = f"{self.clash_royale_api_base_url}players/{encoded_player_tag}"

            response = self.session.get(url, headers=self.clash_royale_headers, timeout=10)
            response.raise_for_status()

            data = response.json()

            battle_stats = data.get('battleCount', 0)
            wins = data.get('wins', 0)
            losses = data.get('losses', 0)
            draws = data.get('draws', 0)
            win_loss_ratio = f"{wins}:{losses}" if losses > 0 else f"{wins}:0 (Undefeated!)"
            win_rate = f"{((wins / battle_stats) * 100):.2f}%" if battle_stats > 0 else "N/A"

            clan_data = data.get('clan')
            clan_name = clan_data.get('name') if clan_data else "No Clan"
            clan_tag = clan_data.get('tag') if clan_data else "N/A"
            clan_role = data.get('role', "N/A")
            if clan_role == "member": clan_role = "Member"
            elif clan_role == "leader": clan_role = "Leader"
            elif clan_role == "elder": clan_role = "Elder"
            elif clan_role == "coLeader": clan_role = "Co-Leader"


            challenge_max_wins = data.get('challengeMaxWins', 'N/A')
            challenge_cards_won = data.get('challengeCardsWon', 'N/A')
            tournament_max_wins = data.get('tournamentMaxWins', 'N/A')
            tournament_cards_won = data.get('tournamentCardsWon', 'N/A')

            donations = data.get('donations', 'N/A')
            donations_received = data.get('donationsReceived', 'N/A')
            total_donations = data.get('totalDonations', 'N/A')

            favorite_card_name = data.get('currentFavouriteCard', {}).get('name', 'N/A')

            completed_achievements = [a for a in data.get('achievements', []) if a.get('completionInfo')]
            achievements_count = len(completed_achievements)


            return {
                "tag": data.get("tag", player_tag),
                "name": data.get("name", "N/A"),
                "level": data.get("expLevel", "N/A"),
                "trophies": data.get("trophies", "N/A"),
                "highest_trophies": data.get("bestTrophies", "N/A"),
                "arena": data.get("arena", {}).get("name", "N/A"),
                "total_battles": battle_stats,
                "wins": wins,
                "losses": losses,
                "draws": draws,
                "win_rate": win_rate,
                "win_loss_ratio": win_loss_ratio,
                "three_crown_wins": data.get("threeCrownWins", "N/A"),
                "clan_name": clan_name,
                "clan_tag": clan_tag,
                "clan_role": clan_role,
                "total_cards_collected": len(data.get("cards", [])),
                "favorite_card": favorite_card_name,
                "challenge_max_wins": challenge_max_wins,
                "challenge_cards_won": challenge_cards_won,
                "tournament_max_wins": tournament_max_wins,
                "tournament_cards_won": tournament_cards_won,
                "donations": donations,
                "donations_received": donations_received,
                "total_donations": total_donations,
                "completed_achievements": achievements_count
            }

        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            error_text = e.response.text if e.response else "No response body."
            if status_code == 404:
                return {"error": "Clash Royale player not found. Check tag for typos."}
            elif status_code == 403:
                return {"error": "Clash Royale API access denied. Check API key or IP whitelist."}
            elif status_code == 429:
                return {"error": "Clash Royale API rate limit exceeded. Please try again in a minute."}
            else:
                return {"error": f"Clash Royale API HTTP error: {status_code} - {error_text}"}
        except requests.exceptions.ConnectionError:
            return {"error": "Clash Royale API connection error. Check your internet."}
        except requests.exceptions.Timeout:
            return {"error": "Clash Royale API request timed out."}
        except json.JSONDecodeError:
            return {"error": "Clash Royale API returned unreadable response."}
        except Exception as e:
            print(f"Unhandled error fetching Clash Royale stats for {player_tag}: {type(e).__name__} - {e}")
            return {"error": f"An unexpected error occurred: {type(e).__name__} - {e}"}

    def get_clash_of_clans_stats(self, player_tag):
        """
        Fetches Clash of Clans stats for a given player tag using the official Supercell API.
        You MUST obtain an API key from https://developer.clashofclans.com/ and whitelist your IP.
        """
        player_tag = player_tag.strip()
        if not player_tag or player_tag == "e.g., #P0L0VYLGC":
            return {"error": "Please enter a valid Clash of Clans player tag (e.g., #P0L0VYLGC)."}

        coc_key = self.api_keys.get("CLASH_OF_CLANS_API_KEY")
        if not coc_key or coc_key == "YOUR_CLASH_OF_CLANS_API_KEY_HERE":
            return {"error": "Clash of Clans API Key is not configured. Please update it in Settings."}

        # Ensure tag starts with '#' if not already present
        if not player_tag.startswith('#'):
            player_tag = '#' + player_tag

        try:
            encoded_player_tag = urllib.parse.quote(player_tag)
            url = f"{self.clash_of_clans_api_base_url}players/{encoded_player_tag}"

            response = self.session.get(url, headers=self.clash_of_clans_headers, timeout=10)
            response.raise_for_status()

            data = response.json()

            clan_data = data.get('clan')
            clan_name = clan_data.get('name') if clan_data else "No Clan"
            clan_tag = clan_data.get('tag') if clan_data else "N/A"
            clan_level = clan_data.get('clanLevel', 'N/A') if clan_data else "N/A"

            league_data = data.get('league')
            league_name = league_data.get('name') if league_data else "Unranked"

            achievements_completed = [a for a in data.get('achievements', []) if a.get('value') == a.get('target')]

            return {
                "tag": data.get("tag", player_tag),
                "name": data.get("name", "N/A"),
                "town_hall_level": data.get("townHallLevel", "N/A"),
                "exp_level": data.get("expLevel", "N/A"),
                "trophies": data.get("trophies", "N/A"),
                "best_trophies": data.get("bestTrophies", "N/A"),
                "versus_trophies": data.get("versusTrophies", "N/A"),
                "best_versus_trophies": data.get("bestVersusTrophies", "N/A"),
                "war_stars": data.get("warStars", "N/A"),
                "attack_wins": data.get("attackWins", "N/A"),
                "defense_wins": data.get("defenseWins", "N/A"),
                "builder_hall_level": data.get("builderHallLevel", "N/A"),
                "donations": data.get("donations", "N/A"),
                "donations_received": data.get("donationsReceived", "N/A"),
                "role": data.get("role", "N/A").title(),
                "clan_name": clan_name,
                "clan_tag": clan_tag,
                "clan_level": clan_level,
                "league": league_name,
                "total_achievements_completed": len(achievements_completed),
                "troops_upgraded": len(data.get('troops', [])),
                "heroes_upgraded": len(data.get('heroes', []))
            }

        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            error_text = e.response.text if e.response else "No response body."
            if status_code == 404:
                return {"error": "Clash of Clans player not found. Check tag for typos."}
            elif status_code == 403:
                return {"error": "Clash of Clans API access denied. Check API key or IP whitelist."}
            elif status_code == 429:
                return {"error": "Clash of Clans API rate limit exceeded. Please try again in a minute."}
            else:
                return {"error": f"Clash of Clans API HTTP error: {status_code} - {error_text}"}
        except requests.exceptions.ConnectionError:
            return {"error": "Clash of Clans API connection error. Check your internet."}
        except requests.exceptions.Timeout:
            return {"error": "Clash of Clans API request timed out."}
        except json.JSONDecodeError:
            return {"error": "Clash of Clans API returned unreadable response."}
        except Exception as e:
            print(f"Unhandled error fetching Clash of Clans stats for {player_tag}: {type(e).__name__} - {e}")
            return {"error": f"An unexpected error occurred: {type(e).__name__} - {e}"}

    def get_minecraft_server_stats(self, server_address):
        """
        Fetches Minecraft server status and stats using api.mcsrvstat.us.
        """
        server_address = server_address.strip()
        if not server_address or server_address == "e.g., mc.hypixel.net":
            return {"error": "Please enter a valid Minecraft server IP or domain."}

        try:
            url = f"{self.minecraft_api_base_url}{urllib.parse.quote(server_address)}"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()

            if not data.get('online'):
                return {"error": "Server is offline or could not be reached."}

            players_data = data.get('players', {})
            version_data = data.get('version', 'N/A')
            motd_data = data.get('motd', {})
            hostname = data.get('hostname', server_address)

            motd_clean = ""
            if motd_data.get('clean'):
                motd_clean = "\n".join(motd_data['clean'])
            elif motd_data.get('raw'):
                motd_clean = "\n".join(motd_data['raw'])


            return {
                "server_address": hostname,
                "status": "Online",
                "online_players": players_data.get('online', 0),
                "max_players": players_data.get('max', 'N/A'),
                "version": version_data,
                "motd": motd_clean,
                "game_mode": data.get('gamemode', 'N/A'),
                "map": data.get('map', 'N/A'),
                "latency_ms": data.get('latency', 'N/A'),
                "software": data.get('software', 'N/A'),
            }

        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            error_text = e.response.text if e.response else "No response body."
            if status_code == 404:
                return {"error": "Minecraft server not found or API endpoint invalid."}
            else:
                return {"error": f"Minecraft API HTTP error: {status_code} - {error_text}"}
        except requests.exceptions.ConnectionError:
            return {"error": "Minecraft API connection error. Check your internet connection."}
        except requests.exceptions.Timeout:
            return {"error": "Minecraft API request timed out after 10 seconds."}
        except json.JSONDecodeError:
            return {"error": "Minecraft API returned unreadable response (not valid JSON)."}
        except Exception as e:
            print(f"Unhandled error fetching Minecraft stats for {server_address}: {type(e).__name__} - {e}")
            return {"error": f"An unexpected error occurred: {type(e).__name__} - {e}"}