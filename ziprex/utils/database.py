import os
import json
from datetime import datetime

DB_FILE = "ziprex_data.json"

DEFAULT = {
	"disclaimer_accepted": False,
	"last_zip": "",
	"last_wordlist": "",
	"found_passwords": [],
	"common_extra": [],
	"recent_zips": [],
	"recent_wordlists": [],
	"settings": {},
}

def _path():
	return DB_FILE

def load_db():
	path = _path()
	if not os.path.isfile(path):
		return dict(DEFAULT)
	try:
		with open(path, "r", encoding="utf-8") as f:
			data = json.load(f)
		for k, v in DEFAULT.items():
			if k not in data:
				data[k] = v if not isinstance(v, (list, dict)) else (v.copy() if isinstance(v, dict) else list(v))
		return data
	except Exception:
		return dict(DEFAULT)

def save_db(data):
	path = _path()
	tmp = path + ".tmp"
	with open(tmp, "w", encoding="utf-8") as f:
		json.dump(data, f, indent=2, ensure_ascii=False)
	os.replace(tmp, path)

def get(key, default=None):
	data = load_db()
	return data.get(key, default)

def set_val(key, value):
	data = load_db()
	data[key] = value
	save_db(data)

def add_found_password(password, zip_path=""):
	data = load_db()
	entry = {
		"password": password,
		"zip": zip_path,
		"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
	}
	found = data.get("found_passwords") or []
	found.insert(0, entry)
	data["found_passwords"] = found[:500]
	extras = data.get("common_extra") or []
	if password and password not in extras:
		extras.insert(0, password)
	data["common_extra"] = extras[:2000]
	if zip_path:
		_push_recent(data, "recent_zips", zip_path, 20)
	save_db(data)

def add_common(password):
	if not password:
		return
	data = load_db()
	extras = data.get("common_extra") or []
	if password not in extras:
		extras.insert(0, password)
		data["common_extra"] = extras[:2000]
		save_db(data)

def get_common_extra():
	return load_db().get("common_extra") or []

def set_last_zip(path):
	data = load_db()
	data["last_zip"] = path or ""
	if path:
		_push_recent(data, "recent_zips", path, 20)
	save_db(data)

def set_last_wordlist(path):
	data = load_db()
	data["last_wordlist"] = path or ""
	if path:
		_push_recent(data, "recent_wordlists", path, 20)
	save_db(data)

def get_last_zip():
	return load_db().get("last_zip") or ""

def get_last_wordlist():
	return load_db().get("last_wordlist") or ""

def get_recent_zips():
	return load_db().get("recent_zips") or []

def get_recent_wordlists():
	return load_db().get("recent_wordlists") or []

def set_disclaimer(accepted=True):
	data = load_db()
	data["disclaimer_accepted"] = bool(accepted)
	save_db(data)

def get_disclaimer():
	return bool(load_db().get("disclaimer_accepted"))

def _push_recent(data, key, value, limit):
	lst = data.get(key) or []
	lst = [x for x in lst if x != value]
	lst.insert(0, value)
	data[key] = lst[:limit]
