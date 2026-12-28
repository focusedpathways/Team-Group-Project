import json
import os
import re
import shutil
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus, urlparse

from menu import (
    BOLD, CYAN, GREEN, PINK, RESET, WIDTH, YELLOW, clear_screen, phone_line
)

# History lives next to this file unless SEARCH_HISTORY_FILE is set (used by Docker).
HISTORY_FILE = os.environ.get(
    "SEARCH_HISTORY_FILE",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_history.json"),
)
SEARCH_URL = "https://www.google.com/search?q="


# ---------- shared screen helpers (also used by todo_list.py) ----------

def draw_screen(title, options):
    """Draw a numbered menu in the phone frame and return the user's choice."""
    clear_screen()
    border = "─" * WIDTH
    colors = [CYAN, PINK, YELLOW, GREEN]

    print()
    print(CYAN + "╭" + border + "╮" + RESET)
    print(phone_line(title.center(WIDTH), PINK + BOLD))
    print(CYAN + "├" + border + "┤" + RESET)
    print(phone_line(""))
    for index, option in enumerate(options):
        print(phone_line(f"  {index + 1}. {option}", colors[index % len(colors)]))
    print(phone_line(""))
    print(CYAN + "╰" + border + "╯" + RESET)
    print()
    return input(YELLOW + f"Choose an option (1-{len(options)}): " + RESET).strip()


def choose_item(items, name, action):
    """Ask for an item's number and return that item, or None if invalid."""
    try:
        choice = int(input(YELLOW + f"\nEnter {name} number to {action}: " + RESET))
    except ValueError:
        print(PINK + "Please enter a valid number." + RESET)
        return None

    if 1 <= choice <= len(items):
        return items[choice - 1]

    print(PINK + f"Invalid {name} number." + RESET)
    return None


def pause():
    input(YELLOW + "\nPress Enter to continue..." + RESET)


# ---------- history storage ----------

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


# ---------- browser ----------

def open_browser(url):
    """Open the user's default browser. Works in WSL and plain Linux/Mac/Windows."""
    # WSL: hand the URL to the Windows default browser
    if shutil.which("wslview"):
        subprocess.run(["wslview", url], check=False)
        return True
    if shutil.which("explorer.exe"):
        # explorer.exe returns exit code 1 even on success, so ignore it
        subprocess.run(["explorer.exe", url], check=False)
        return True
    return webbrowser.open(url)


# ---------- helpers ----------

def looks_like_url(text):
    return bool(re.match(r"^(https?://)?([\w-]+\.)+[a-z]{2,}(/\S*)?$", text.strip(), re.I))


def build_url(text):
    """Return (url, site_name) for either a typed website or a search phrase."""
    text = text.strip()
    if looks_like_url(text):
        url = text if text.lower().startswith("http") else "https://" + text
    else:
        url = SEARCH_URL + quote_plus(text)
    site = urlparse(url).netloc.replace("www.", "")
    return url, site


# ---------- main functions ----------

def search(query):
    """Open a search (or website) in the default browser and record it in history."""
    query = query.strip()
    if not query:
        print(PINK + "Please enter something to search for." + RESET)
        return False

    url, site = build_url(query)
    if not open_browser(url):
        print(PINK + "Could not open a browser. Copy this link instead:" + RESET)
        print(url)
        return False

    history = load_history()
    history.append({
        "query": query,
        "site": site,
        "url": url,
        "visited": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    save_history(history)
    print(GREEN + f"Opening {site}..." + RESET)
    return True


def view_history():
    history = load_history()
    if not history:
        print(PINK + "No search history." + RESET)
        return

    for index, entry in enumerate(history, start=1):
        print(CYAN + BOLD + f"\nSearch #{index}" + RESET)
        print(PINK + "Website: " + RESET + entry["site"])
        print(PINK + "Search:  " + RESET + entry["query"])
        print(PINK + "Visited: " + RESET + entry["visited"])


def rerun_search():
    view_history()
    history = load_history()
    if not history:
        return

    entry = choose_item(history, "search", "run again")
    if entry is not None:
        search(entry["query"])


def clear_history():
    if not load_history():
        print(PINK + "No search history." + RESET)
        return
    confirm = input(YELLOW + "Clear all search history? (y/n): " + RESET).strip().lower()
    if confirm == "y":
        save_history([])
        print(GREEN + "Search history cleared." + RESET)
    else:
        print(YELLOW + "History not cleared." + RESET)


def search_menu():
    options = ["New Search", "View History", "Re-run a Search", "Clear History", "Back"]

    while True:
        choice = draw_screen("INTERNET", options)

        if choice == "1":
            search(input(YELLOW + "Enter a search or website: " + RESET))
        elif choice == "2":
            view_history()
        elif choice == "3":
            rerun_search()
        elif choice == "4":
            clear_history()
        elif choice == "5":
            break
        else:
            print(PINK + "Oops! That's not an option. Please pick 1-5." + RESET)

        pause()


if __name__ == "__main__":
    search_menu()
