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

def build_banner():
	from .widgets import draw_box_top, draw_box_bottom, draw_box_row
	cores = _cores()
	lines = [LOGO]
	import io
	import contextlib
	buf = io.StringIO()
	with contextlib.redirect_stdout(buf):
		draw_box_top("", 48)
		draw_box_row(f"{B}{M}PASSWORD RECOVERY ENGINE{R}", 48)
		draw_box_row(f"{Y}v{VERSION}{R}  {C}·{R}  {W}by {AUTHOR}{R}  {C}·{R}  {G}{cores} cores{R}", 48)
		draw_box_bottom(48)
	lines.append(buf.getvalue())
	return "\n".join(lines)

BANNER = build_banner()

def clear():
	os.system("cls" if os.name == "nt" else "clear")

def print_banner():
	clear()
	print(build_banner())
