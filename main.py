from menu import show_welcome, show_menu
from contacts import contacts_menu
from internet_search import search_menu, load_history
from internet_search import load_history as load_history


def main():
    show_welcome()
    while True:
        choice = show_menu()
        if choice == "1":
            contacts_menu()
        elif choice == "2":
            search_menu()
        elif choice == "3":
            input("Tasks is coming soon. Press Enter...")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            input("Please pick 1, 2, 3 or 4. Press Enter...")


if __name__ == "__main__":
    main()