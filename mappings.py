"""
Save and load controller-to-key/mouse mappings from mappings.json.
"""
import os, json
import state

MAP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mappings.json")


def save_maps():
    """Persist current btn_map and axis_map to disk."""
    data = {
        "buttons": {str(k): v for k, v in state.btn_map.items()},
        "axes":    {str(k): v for k, v in state.axis_map.items()},
    }
    try:
        with open(MAP_FILE, "w") as f:
            json.dump(data, f, indent=2)
        print(f"  [mappings] Saved to {MAP_FILE}")
    except Exception as e:
        print(f"  [mappings] Save error: {e}")


def load_maps():
    """Load btn_map and axis_map from disk (if file exists)."""
    try:
        with open(MAP_FILE) as f:
            data = json.load(f)
        state.btn_map  = {int(k): v for k, v in data.get("buttons", {}).items()}
        state.axis_map = {int(k): v for k, v in data.get("axes", {}).items()}
        print(f"  [mappings] Loaded button mappings: {state.btn_map}")
        print(f"  [mappings] Loaded axis mappings:   {state.axis_map}")
    except FileNotFoundError:
        print(f"  [mappings] No mappings file found, starting fresh.")
    except Exception as e:
        print(f"  [mappings] Load error: {e}")
