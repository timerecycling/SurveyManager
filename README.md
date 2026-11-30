
## Command line utility for managing coordinate-pair lists and producing survey products. 
 
# Business Problem
A survey company has been using pen & paper for recording data, and doing most processing tasks using manual entry on a laptop. This app puts everything onto a laptop in a simple text interface, simplifying job tasks for surveyors.
 

# Business Question
How can we produce useful survey products using a simple Python program? SurveyManager lets surveyors enter, view, load, and save coordinates, calculate distances and areas, and display selected coordinates on a map.
 
 # How to run
- From the repository root, run `python alpha_build/main.py`
- Choose a menu option. Geofence mapping requires Tkinter and internet access to fetch OpenStreetMap tiles.
 

# Menu Options
1. View Coordinates
2. Distance
3. Area
4. Geofence
5. Load Data
6. Save Coordinates
7. Input Coordinates
0. Exit
 
# Files 
- 'alpha_build/main.py' - main menu loop
- 'alpha_build/calc_area.py' - calculates the spherical area enclosed by three or more coordinate pairs.
- 'alpha_build/calc_dist.py' - sums Haversine distances between consecutive selected coordinate pairs.
- 'alpha_build/create_state.py' - creates the shared state structure for coordinate data.
- 'alpha_build/csv_exporter.py' - exports selected coordinates to a CSV file.
- 'alpha_build/geofence.py' - displays selected coordinates and their boundary on OpenStreetMap tiles.
- 'alpha_build/input_coords.py' - prompts the user to add or update coordinate pairs in decimal degrees.
- 'alpha_build/list_data_files.py' - creates and lists the repository's data directory for saving files.
- 'alpha_build/load_data.py' - loads coordinates from a JSON file. WARNING: This replaces the coordinates in session memory.
- 'alpha_build/read_survey_file.py' - reads and validates a selected JSON file before appending data.
- 'alpha_build/save_data.py' - saves selected coordinates by appending to JSON, replacing JSON contents, or exporting to CSV.
- 'alpha_build/select_coordinates.py' - prompts the user to select coordinates for operations such as calculations and viewing.
- 'alpha_build/validator.py' - checks required coordinate fields and numeric values before JSON saving.
- 'alpha_build/view_coords.py' - prints selected coordinates in a table format.
- 'alpha_build/write_survey_file.py' - writes coordinate data to a JSON file.
 
 # Author
 Jesse
