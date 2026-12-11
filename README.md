# SurveyManager

Command line utility for managing coordinate-pair lists and producing survey products.

# Business Problem

A survey company has been using pen & paper for recording data, and doing most processing tasks manually on a laptop. This app puts everything on the laptop in a simple text interface, simplifying job tasks for surveyors.

# Business Question

How can we produce useful survey products using a simple Python program? Enter or load coordinate pairs, measure distance and area, plot a boundary on a map, and save or export the points you need.

# How to run

- Clone or download a ZIP archive of the repository from GitHub.
- From the repository folder, run `python alpha_build/main.py` with Python 3.
- To try the sample survey, choose **5. Load Data** and enter `alpha_build/coordinates.json`.
- Geofence mapping needs Tkinter and a graphical display. It uses cached OpenStreetMap tiles when available and needs an internet connection to fetch new ones.

# Menu Options

- **1. View Coordinates** - Show selected points in a table with their source, latitude, longitude, and order.
- **2. Distance** - Add up the distances between two or more selected points in the order you choose. Results are in meters or kilometers.
- **3. Area** - Estimate the area inside a boundary of three or more points. Results are in square meters or square kilometers.
- **4. Geofence** - Draw a boundary around three or more selected points on an OpenStreetMap map.
- **5. Load Data** - Open a JSON survey. Loading a file leaves session memory intact.
- **6. Save Coordinates** - Append to a JSON file, replace its contents, or export the selected points to CSV. The app asks before replacing a JSON file or overwriting a CSV. If names conflict in a JSON save, choose which point to keep or cancel the save.
- **7. Input Coordinates** - Add or update named points in session memory or the loaded survey. Enter latitude and longitude in decimal degrees.
- **0. Exit** - Close the app. The app asks before discarding unsaved edits to the loaded survey.

For viewing, measuring, mapping, saving, or exporting, choose session memory, the loaded file, or both. Use the displayed point numbers, such as `3,1,2` or `1-3`, or press Enter to select all. For area and geofence, select the points in the order they follow the boundary.

Session memory and the loaded survey are separate. To update the loaded survey on disk, use **Save Coordinates** and save the edited points back to that file. A filename without a folder uses the project's `data/` folder. You can also enter a path to a file elsewhere.

# Files

- `main.py` - runs the main menu.
- `calc_area.py` - estimates polygon area from three or more coordinate pairs.
- `calc_dist.py` - adds up distances between consecutive points.
- `create_state.py` - keeps track of session memory and the loaded survey.
- `csv_exporter.py` - exports selected points to CSV.
- `geofence.py` - draws the selected boundary over OpenStreetMap tiles.
- `input_coords.py` - adds or updates named points in the chosen source.
- `list_data_files.py` - lists survey and export files in the project's data folder.
- `load_data.py` - loads a JSON survey into the loaded-file source.
- `read_survey_file.py` - reads and checks JSON surveys before loading or appending.
- `save_data.py` - handles JSON saves and CSV exports from the selected points.
- `select_coordinates.py` - lets users choose a source and select points by number.
- `validator.py` - checks point names, coordinate values, and required fields.
- `view_coords.py` - displays selected points in a table.
- `write_survey_file.py` - writes survey data to JSON.
- `coordinates.json` - sample survey in the `alpha_build/` folder.

# Author

Jesse
