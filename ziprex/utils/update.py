import sys
from ..constants import VERSION, GITHUB_RAW
from ..ui.colors import info, success, warning, error, ask

try:
	import requests
except ImportError:
	requests = None

def check_for_updates(silent=False):
	if requests is None:
		if not silent:
			warning("requests not installed. Skipping update check.")
		return
	try:
		url = f"{GITHUB_RAW}/VERSION"
		r = requests.get(url, timeout=5)
		if r.status_code == 200:
			remote = r.text.strip()
			if remote != VERSION:
				if not silent:
					warning(f"New version available: {remote} (you have {VERSION})")
					ans = ask("Update now? (y/n): ").lower()
					if ans == "y":
						update_self()
				else:
					return remote
			else:
				if not silent:
					success(f"You are on the latest version ({VERSION})")
	except Exception:
		if not silent:
			warning("Could not check for updates.")
	return None

def update_self():
	if requests is None:
		error("requests required for auto-update.")
		return
	try:
		info("Downloading latest package files ...")
		r = requests.get(f"{GITHUB_RAW}/ziprex.py", timeout=30)
		if r.status_code == 200:
			with open("ziprex.py", "w", encoding="utf-8") as f:
				f.write(r.text)
			success("Updated successfully. Please restart ZipRex.")
			sys.exit(0)
		else:
			error("Update failed.")
	except Exception as e:
		error(f"Update error: {e}")
