import sys
import time
from ..ui.banner import print_banner
from ..ui.colors import Colors, success, error, ask
from .database import get_disclaimer, set_disclaimer

def check_disclaimer():
	if get_disclaimer():
		return True
	print_banner()
	print(f"{Colors.Y}{Colors.BR}{'='*60}{Colors.RST}")
	print(f"{Colors.Y}{Colors.BR}  LEGAL & ETHICAL NOTICE{Colors.RST}")
	print(f"{Colors.Y}{Colors.BR}{'='*60}{Colors.RST}")
	print()
	print(f"{Colors.BR}  ZipRex is intended ONLY for recovering passwords of ZIP")
	print(f"  archives that YOU OWN and have forgotten the password for.")
	print()
	print(f"  Using this tool on files you do not own or without")
	print(f"  proper authorization is illegal and unethical.")
	print()
	print(f"  By continuing you confirm that:")
	print(f"    1. The ZIP file belongs to you")
	print(f"    2. You have legal right to recover its password")
	print(f"    3. You will not use ZipRex for any malicious purpose{Colors.RST}")
	print()
	print(f"{Colors.Y}{Colors.BR}{'='*60}{Colors.RST}")
	print()
	ans = ask("Type 'I OWN THIS FILE' to continue: ")
	if ans.strip().upper() == "I OWN THIS FILE":
		set_disclaimer(True)
		success("Disclaimer accepted. Welcome to ZipRex.")
		time.sleep(1.0)
		return True
	error("Disclaimer not accepted. Exiting.")
	sys.exit(0)
