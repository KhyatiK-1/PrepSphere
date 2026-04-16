import json
import os
from werkzeug.security import generate_password_hash, check_password_hash

USER_FILE = "users.json"

def load_users():
    if not os.path.exists(USER_FILE):
        return {}
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

def create_user(username, password):
    users = load_users()

    if username in users:
        return False

    # FIX 1: Hash password before storing (was plain text)
    # FIX 2: Initialize with "topics" dict (was "plans" list — mismatched with rest of app)
    users[username] = {
        "password": generate_password_hash(password),
        "topics": {},
        "progress": {}
    }

    save_users(users)
    return True

def validate_user(username, password):
    users = load_users()

    # FIX 3: Use check_password_hash instead of plain text comparison
    if username in users and check_password_hash(users[username]["password"], password):
        return True

    return False