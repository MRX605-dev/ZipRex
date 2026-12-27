import os
import sys
import time
import subprocess
from ..constants import VERSION, GITHUB_RAW, GITHUB_REPO
from ..ui.colors import info, success, warning, error, ask

try:
	import requests
except ImportError:
	requests = None

def _restart_self():
	try:
		python = sys.executable
		os.execv(python, [python] + sys.argv)
	except Exception:
		try:
			os.execv(sys.argv[0], sys.argv)
		except Exception as e:
			error(f"Could not auto-restart: {e}")
			warning("Please restart ZipRex manually.")
			sys.exit(0)

def _git_available():
	try:
		r = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=5)
		return r.returncode == 0
	except Exception:
		return False

def _in_git_repo():
	try:
		r = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"],
						   capture_output=True, text=True, timeout=5)
		return r.returncode == 0 and r.stdout.strip() == "true"
	except Exception:
		return False

def _git_pull(silent=False):
	try:
		if not silent:
			info("Running git pull ...")
		r = subprocess.run(["git", "pull"], capture_output=True, text=True, timeout=60)
		out = ((r.stdout or "") + (r.stderr or "")).strip()
		if r.returncode == 0:
			if "Already up to date" in out or "Already up-to-date" in out:
				if not silent:
					success("Already up to date (git).")
				return None
			if not silent:
				success("Updated successfully. Restarting ZipRex...")
				time.sleep(1)
				_restart_self()
			return out
		else:
			if not silent:
				error("git pull failed:")
				if out:
					print(out)
			return None
	except Exception as e:
		if not silent:
			error(f"git pull error: {e}")
		return None

def _check_updates_git(silent=False):
	try:
		subprocess.run(["git", "fetch", "--quiet"], capture_output=True, text=True, timeout=30)
	except Exception as e:
		if not silent:
			warning(f"Could not reach git remote: {e}")
		return None
	try:
		r = subprocess.run(["git", "rev-list", "HEAD..@{u}", "--count"],
						   capture_output=True, text=True, timeout=10)
		if r.returncode != 0:
			return _git_pull(silent)
		behind = int((r.stdout or "0").strip() or 0)
	except Exception:
		return _git_pull(silent)
	if behind <= 0:
		if not silent:
			success(f"You are on the latest version ({VERSION}).")
		return None
	if silent:
		return None
	warning(f"{behind} new commit(s) available on GitHub.")
	try:
		ans = ask("Pull latest changes now? (y/n): ").lower()
	except (EOFError, KeyboardInterrupt):
		ans = "n"
	if ans == "y":
		return _git_pull(silent=False)
	return None

def _check_updates_http(silent=False):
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

def check_for_updates(silent=False):
	if _git_available() and _in_git_repo():
		return _check_updates_git(silent)
	return _check_updates_http(silent)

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
			"ziprex/core/ordering.py",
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
			success(f"Updated {ok} file(s). Restarting ZipRex...")
			time.sleep(1)
			_restart_self()
		else:
			error("Update failed. No files downloaded.")
	except Exception as e:
		error(f"Update error: {e}")
