# Create the shared state used by every survey operation.
def create_state():
    state = {
        "loaded_filename": None,
        "memory": {},
        "file_data": {},
    }

    return state
