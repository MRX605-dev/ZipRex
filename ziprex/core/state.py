import os
import json
from datetime import datetime
from ..constants import STATE_FILE, FOUND_FILE, COMMON_PASSWORDS
from ..ui.colors import success

EXTRA_COMMON = "common_extra.txt"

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

def load_extra_commons():
	extra = []
	if os.path.exists(EXTRA_COMMON):
		try:
			with open(EXTRA_COMMON, "r", encoding="utf-8", errors="ignore") as f:
				for line in f:
					p = line.strip()
					if p:
						extra.append(p)
		except Exception:
			pass
	return extra

def add_to_common(password):
	if not password:
		return
	pwd = password.strip()
	if not pwd:
		return
	existing = set(COMMON_PASSWORDS)
	existing.update(load_extra_commons())
	if pwd in existing:
		return
	COMMON_PASSWORDS.insert(0, pwd)
	try:
		with open(EXTRA_COMMON, "a", encoding="utf-8") as f:
			f.write(pwd + "\n")
	except Exception:
		pass

def save_found(password, zip_path):
	ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
	line = f"[{ts}] {zip_path} => {password}\n"
	with open(FOUND_FILE, "a", encoding="utf-8") as f:
		f.write(line)
	add_to_common(password)
	success(f"Password saved to {FOUND_FILE}")
	success("Also added to common passwords list")
