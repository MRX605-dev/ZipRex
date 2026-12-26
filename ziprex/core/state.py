import os
import json
from datetime import datetime
from ..constants import STATE_FILE, FOUND_FILE
from ..ui.colors import success

def save_state(state):
	with open(STATE_FILE, "w") as f:
		json.dump(state, f, indent=2)

def load_state():
	if os.path.exists(STATE_FILE):
		try:
			with open(STATE_FILE, "r") as f:
				return json.load(f)
		except Exception:
			pass
	return None

def clear_state():
	if os.path.exists(STATE_FILE):
		os.remove(STATE_FILE)

def save_found(password, zip_path):
	ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
	line = f"[{ts}] {zip_path} => {password}\n"
	with open(FOUND_FILE, "a", encoding="utf-8") as f:
		f.write(line)
	success(f"Password saved to {FOUND_FILE}")
