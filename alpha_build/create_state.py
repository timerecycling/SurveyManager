# Initialize separate memory and loaded datasets.
def create_state():
    state = {
        "loaded_filename": None,
        "memory": {},
        "file_data": {},
        "loaded_dirty": False,
    }

    return state
