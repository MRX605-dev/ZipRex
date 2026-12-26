import os
from ..constants import AUTHOR, VERSION

try:
	from colorama import Fore, Style
except ImportError:
	class Fore:
		CYAN = MAGENTA = YELLOW = WHITE = ""
	class Style:
		BRIGHT = RESET_ALL = ""

B = Style.BRIGHT
R = Style.RESET_ALL

BANNER = f"""
{B}{Fore.CYAN}
  ███████╗██╗██████╗ ██████╗ ███████╗██╗  ██╗
  ╚══███╔╝██║██╔══██╗██╔══██╗██╔════╝╚██╗██╔╝
    ███╔╝ ██║██████╔╝██████╔╝█████╗   ╚███╔╝ 
   ███╔╝  ██║██╔═══╝ ██╔══██╗██╔══╝   ██╔██╗ 
  ███████╗██║██║     ██║  ██║███████╗██╔╝ ██╗
  ╚══════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{R}
{B}{Fore.MAGENTA}          Forgot it? ZipRex gets it back.{R}
{B}{Fore.YELLOW}              by {AUTHOR}  |  v{VERSION}{R}
"""

def clear():
	os.system("cls" if os.name == "nt" else "clear")

def print_banner():
	clear()
	print(BANNER)
