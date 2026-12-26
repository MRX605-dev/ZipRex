try:
	from colorama import init, Fore, Style, Back
	init(autoreset=True)
except ImportError:
	class Fore:
		RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = RESET = ""
	class Style:
		BRIGHT = RESET_ALL = ""
	class Back:
		BLACK = ""

class Colors:
	R = Fore.RED
	G = Fore.GREEN
	Y = Fore.YELLOW
	C = Fore.CYAN
	M = Fore.MAGENTA
	B = Fore.BLUE
	W = Fore.WHITE
	RST = Style.RESET_ALL
	BR = Style.BRIGHT

def info(msg):
	print(f"{Colors.C}[*]{Colors.RST} {msg}")

def success(msg):
	print(f"{Colors.G}[+]{Colors.RST} {msg}")

def warning(msg):
	print(f"{Colors.Y}[!]{Colors.RST} {msg}")

def error(msg):
	print(f"{Colors.R}[-]{Colors.RST} {msg}")

def ask(prompt):
	return input(f"{Colors.M}[?]{Colors.RST} {prompt}").strip()
