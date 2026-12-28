import json
import os
import re
import shutil
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus, urlparse

# History lives next to this file unless SEARCH_HISTORY_FILE is set (used by Docker).
HISTORY_FILE = os.environ.get(
    "SEARCH_HISTORY_FILE",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_history.json"),
)
SEARCH_URL = "https://www.google.com/search?q="

# Same neon colors and phone width as menu.py (kept here so this file stands alone
# and does not import menu.py, which imports this file).
CYAN = "\033[96m"
PINK = "\033[95m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BOLD = "\033[1m"
RESET = "\033[0m"
WIDTH = 30


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def phone_line(text, color=""):
    padded = text.ljust(WIDTH)[:WIDTH]
    return CYAN + "│" + RESET + color + padded + RESET + CYAN + "│" + RESET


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
    history = load_history()
    if not history:
        print(PINK + "No search history." + RESET)
        return

    view_history()
    try:
        choice = int(input(YELLOW + "\nEnter search number to run again: " + RESET))
        if 1 <= choice <= len(history):
            search(history[choice - 1]["query"])
        else:
            print(PINK + "Invalid search number." + RESET)
    except ValueError:
        print(PINK + "Please enter a valid number." + RESET)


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


def show_search_menu():
    """Draw the Internet screen in the phone frame and return the user's choice."""
    clear_screen()
    top = CYAN + "╭" + "─" * WIDTH + "╮" + RESET
    divider = CYAN + "├" + "─" * WIDTH + "┤" + RESET
    bottom = CYAN + "╰" + "─" * WIDTH + "╯" + RESET

    print()
    print(top)
    print(phone_line("INTERNET".center(WIDTH), PINK + BOLD))
    print(divider)
    print(phone_line(""))
    print(phone_line("  1. New Search", CYAN))
    print(phone_line("  2. View History", PINK))
    print(phone_line("  3. Re-run a Search", YELLOW))
    print(phone_line("  4. Clear History", GREEN))
    print(phone_line("  5. Back", CYAN))
    print(phone_line(""))
    print(bottom)
    print()
    return input(YELLOW + "Choose an option (1-5): " + RESET).strip()


def search_menu():
    while True:
        choice = show_search_menu()

        if choice == "1":
            search(input(YELLOW + "Enter a search or website: " + RESET))
            pause()
        elif choice == "2":
            view_history()
            pause()
        elif choice == "3":
            rerun_search()
            pause()
        elif choice == "4":
            clear_history()
            pause()
        elif choice == "5":
            break
        else:
            print(PINK + "Oops! That's not an option. Please pick 1-5." + RESET)
            pause()


if __name__ == "__main__":
    search_menu()
