import json
import os

def load_json(file, default=None):
    if not os.path.exists(file):
        return default if default is not None else {}
    with open(file, "r") as f:
        return json.load(f)

def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f)
