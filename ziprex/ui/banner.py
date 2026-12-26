import os
from ..constants import AUTHOR, VERSION
from .colors import Colors

try:
	from colorama import Fore, Style
except ImportError:
	class Fore:
		CYAN = MAGENTA = YELLOW = ""
	class Style:
		BRIGHT = RESET_ALL = ""

BANNER = f"""
{Fore.CYAN}{Style.BRIGHT}
  ███████╗██╗██████╗ ██████╗ ███████╗██╗  ██╗
  ╚══███╔╝██║██╔══██╗██╔══██╗██╔════╝╚██╗██╔╝
    ███╔╝ ██║██████╔╝██████╔╝█████╗   ╚███╔╝ 
   ███╔╝  ██║██╔═══╝ ██╔══██╗██╔══╝   ██╔██╗ 
  ███████╗██║██║     ██║  ██║███████╗██╔╝ ██╗
  ╚══════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{Style.RESET_ALL}
{Fore.MAGENTA}          Forgot it? ZipRex gets it back.{Style.RESET_ALL}
{Fore.YELLOW}              by {AUTHOR}  |  v{VERSION}{Style.RESET_ALL}
"""

def clear():
	os.system("cls" if os.name == "nt" else "clear")

def print_banner():
	clear()
	print(BANNER)
