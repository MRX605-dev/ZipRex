try:
	from colorama import init, Fore, Style, Back
	init(autoreset=False)
except ImportError:
	class Fore:
		RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = RESET = ""
	class Style:
		BRIGHT = RESET_ALL = NORMAL = ""
	class Back:
		BLACK = ""

class Colors:
	R = Fore.RED + Style.BRIGHT
	G = Fore.GREEN + Style.BRIGHT
	Y = Fore.YELLOW + Style.BRIGHT
	C = Fore.CYAN + Style.BRIGHT
	M = Fore.MAGENTA + Style.BRIGHT
	B = Fore.BLUE + Style.BRIGHT
	W = Fore.WHITE + Style.BRIGHT
	RST = Style.RESET_ALL
	BR = Style.BRIGHT

def info(msg):
	print(f"{Colors.C}[*]{Colors.RST} {Colors.BR}{msg}{Colors.RST}")

def success(msg):
	print(f"{Colors.G}[+]{Colors.RST} {Colors.BR}{msg}{Colors.RST}")

def warning(msg):
	print(f"{Colors.Y}[!]{Colors.RST} {Colors.BR}{msg}{Colors.RST}")

def error(msg):
	print(f"{Colors.R}[-]{Colors.RST} {Colors.BR}{msg}{Colors.RST}")

def ask(prompt):
	return input(f"{Colors.M}[?]{Colors.RST} {Colors.BR}{prompt}{Colors.RST}").strip()
