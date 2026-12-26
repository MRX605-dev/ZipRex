import os
import sys
from ..constants import VERSION, GITHUB_RAW, GITHUB_REPO
from ..ui.colors import info, success, warning, error, ask

try:
	import requests
except ImportError:
	requests = None

def check_for_updates(silent=False):
	if requests is None:
		if not silent:
			warning("requests not installed. Skipping update check.")
		return None
	remote = None
	try:
		url = f"{GITHUB_RAW}/VERSION"
		r = requests.get(url, timeout=8)
		if r.status_code == 200:
			remote = r.text.strip().splitlines()[0].strip()
	except Exception:
		remote = None

	if remote is None:
		try:
			api = f"https://api.github.com/repos/{GITHUB_REPO}/contents/VERSION"
			r = requests.get(api, timeout=8, headers={"Accept": "application/vnd.github.raw"})
			if r.status_code == 200:
				remote = r.text.strip().splitlines()[0].strip()
		except Exception:
			remote = None

	if remote is None:
		if not silent:
			warning("Could not reach GitHub. Check network or repo VERSION file.")
		return None

	if remote != VERSION:
		if not silent:
			warning(f"New version available: {remote} (you have {VERSION})")
			ans = ask("Update now? (y/n): ").lower()
			if ans == "y":
				update_self()
		return remote
	else:
		if not silent:
			success(f"You are on the latest version ({VERSION})")
		return None

def update_self():
	if requests is None:
		error("requests required for auto-update.")
		return
	try:
		info("Downloading latest ziprex package files ...")
		base = GITHUB_RAW
		files = [
			"ziprex.py",
			"VERSION",
			"ziprex/__main__.py",
			"ziprex/constants.py",
			"ziprex/ui/menu.py",
			"ziprex/ui/widgets.py",
			"ziprex/ui/banner.py",
			"ziprex/ui/colors.py",
			"ziprex/core/engine.py",
			"ziprex/core/state.py",
			"ziprex/utils/update.py",
		]
		ok = 0
		for rel in files:
			try:
				r = requests.get(f"{base}/{rel}", timeout=20)
				if r.status_code == 200:
					path = rel
					os_dir = os.path.dirname(path)
					if os_dir and not os.path.isdir(os_dir):
						os.makedirs(os_dir, exist_ok=True)
					with open(path, "w", encoding="utf-8") as f:
						f.write(r.text)
					ok += 1
			except Exception:
				pass
		if ok:
			success(f"Updated {ok} file(s). Please restart ZipRex.")
			sys.exit(0)
		else:
			error("Update failed. No files downloaded.")
	except Exception as e:
		error(f"Update error: {e}")
