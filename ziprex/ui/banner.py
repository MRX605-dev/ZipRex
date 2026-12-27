import os
from ..constants import AUTHOR, VERSION

try:
	from colorama import Fore, Style
except ImportError:
	class Fore:
		CYAN = MAGENTA = YELLOW = WHITE = GREEN = ""
	class Style:
		BRIGHT = RESET_ALL = ""

B = Style.BRIGHT
R = Style.RESET_ALL
C = Fore.CYAN
M = Fore.MAGENTA
Y = Fore.YELLOW
W = Fore.WHITE
G = Fore.GREEN

LOGO = f"""{B}{C}
  ███████╗██╗██████╗ ██████╗ ███████╗██╗  ██╗
  ╚══███╔╝██║██╔══██╗██╔══██╗██╔════╝╚██╗██╔╝
    ███╔╝ ██║██████╔╝██████╔╝█████╗   ╚███╔╝
   ███╔╝  ██║██╔═══╝ ██╔══██╗██╔══╝   ██╔██╗
  ███████╗██║██║     ██║  ██║███████╗██╔╝ ██╗
  ╚══════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{R}"""

def _cores():
	try:
		return os.cpu_count() or 1
	except Exception:
		return 1

def build_banner(zip_path=None, enc=None):
	from .widgets import draw_dashboard_panel
	import io
	import contextlib
	buf = io.StringIO()
	with contextlib.redirect_stdout(buf):
		draw_dashboard_panel(VERSION, AUTHOR, _cores(), zip_path, enc)
	return LOGO + "\n" + buf.getvalue()

BANNER = build_banner()

def clear():
	os.system("cls" if os.name == "nt" else "clear")

def print_banner():
	clear()
	print(build_banner())
