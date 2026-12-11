from create_state import create_state
from calc_area import calc_area
from calc_dist import calc_dist
from geofence import geofence
from input_coords import input_coords
from load_data import load_into_state
from save_data import save_data
from view_coords import view_coords


# Run the survey menu.
def main():
    state = create_state()

    while True:
        print("\nWaldo's Locate & Survey")
        print("1. View Coordinates")
        print("2. Distance")
        print("3. Area")
        print("4. Geofence")
        print("5. Load Data")
        print("6. Save Coordinates")
        print("7. Input Coordinates")
        print("0. Exit")
        try:
            choice = input("Select an option's #: ").strip()

            if choice == "1":
                view_coords(state)
            elif choice == "2":
                calc_dist(state)
            elif choice == "3":
                calc_area(state)
            elif choice == "4":
                geofence(state)
            elif choice == "5":
                load_into_state(state)
            elif choice == "6":
                save_data(state)
            elif choice == "7":
                input_coords(state)
            elif choice == "0":
                if state["loaded_dirty"]:
                    confirm = input("Exit and discard unsaved changes to the loaded survey? (y/n): ")
                    if confirm.strip().lower() not in ("y", "yes"):
                        continue
                print("Goodbye.")
                break
            else:
                print("That option is not on the menu. Please choose again.")
        except EOFError:
            if state["loaded_dirty"]:
                print("\nUnsaved changes to the loaded survey will be discarded.")
            print("\nEnd of input. Goodbye.")
            break
        except KeyboardInterrupt:
            if state["loaded_dirty"]:
                print("\nCancelled. Unsaved changes are still in the loaded survey.")
            else:
                print("\nCancelled.")


if __name__ == "__main__":
    main()
