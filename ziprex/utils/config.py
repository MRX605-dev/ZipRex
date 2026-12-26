import os
import sys
import json
import time
from ..constants import CONFIG_FILE
from ..ui.banner import print_banner
from ..ui.colors import Colors, success, error, ask

def load_config():
	if os.path.exists(CONFIG_FILE):
		try:
			with open(CONFIG_FILE, "r") as f:
				return json.load(f)
		except Exception:
			pass
	return {}

def save_config(cfg):
	with open(CONFIG_FILE, "w") as f:
		json.dump(cfg, f, indent=2)

def check_disclaimer():
	cfg = load_config()
	if cfg.get("disclaimer_accepted"):
		return True
	print_banner()
	print(f"{Colors.Y}{Colors.BR}{'='*60}{Colors.RST}")
	print(f"{Colors.Y}  LEGAL & ETHICAL NOTICE{Colors.RST}")
	print(f"{Colors.Y}{'='*60}{Colors.RST}")
	print()
	print("  ZipRex is intended ONLY for recovering passwords of ZIP")
	print("  archives that YOU OWN and have forgotten the password for.")
	print()
	print("  Using this tool on files you do not own or without")
	print("  proper authorization is illegal and unethical.")
	print()
	print("  By continuing you confirm that:")
	print("    1. The ZIP file belongs to you")
	print("    2. You have legal right to recover its password")
	print("    3. You will not use ZipRex for any malicious purpose")
	print()
	print(f"{Colors.Y}{'='*60}{Colors.RST}")
	print()
	ans = ask("Type 'I OWN THIS FILE' to continue: ")
	if ans.strip().upper() == "I OWN THIS FILE":
		cfg["disclaimer_accepted"] = True
		save_config(cfg)
		success("Disclaimer accepted. Welcome to ZipRex.")
		time.sleep(1.2)
		return True
	error("Disclaimer not accepted. Exiting.")
	sys.exit(0)
