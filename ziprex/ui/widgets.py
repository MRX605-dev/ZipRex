import os
import sys
import tty
import termios
import select

try:
	from colorama import init, Fore, Style
	init(autoreset=False)
except ImportError:
	class Fore:
		RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = RESET = ""
	class Style:
		BRIGHT = RESET_ALL = NORMAL = ""

B = Style.BRIGHT
R = Style.RESET_ALL
C = Fore.CYAN
G = Fore.GREEN
Y = Fore.YELLOW
M = Fore.MAGENTA
W = Fore.WHITE
RD = Fore.RED

ARROW = "›"

def _get_key():
	fd = sys.stdin.fileno()
	try:
		old = termios.tcgetattr(fd)
	except Exception:
		return None
	try:
		tty.setcbreak(fd)
		ch = sys.stdin.read(1)
		if ch == "\x1b":
			rest = ""
			for _ in range(2):
				if select.select([sys.stdin], [], [], 0.05)[0]:
					rest += sys.stdin.read(1)
				else:
					break
			seq = ch + rest
			if seq == "\x1b[A" or seq.endswith("A"):
				return "UP"
			if seq == "\x1b[B" or seq.endswith("B"):
				return "DOWN"
			if seq == "\x1b[C" or seq.endswith("C"):
				return "RIGHT"
			if seq == "\x1b[D" or seq.endswith("D"):
				return "LEFT"
			while select.select([sys.stdin], [], [], 0.01)[0]:
				sys.stdin.read(1)
			return "ESC"
		if ch in ("\r", "\n"):
			return "ENTER"
		if ch == "\x03":
			raise KeyboardInterrupt
		if ch in ("\x7f", "\b"):
			return "BACK"
		return ch
	finally:
		try:
			termios.tcsetattr(fd, termios.TCSADRAIN, old)
		except Exception:
			pass

def _norm(s):
	return (s or "").strip().lower()

WORD_MAP = {
	"0": 0, "zero": 0, "exit": 0, "quit": 0, "q": 0,
	"1": 1, "one": 1, "first": 1, "a": 1, "i": 1,
	"2": 2, "two": 2, "second": 2, "b": 2, "ii": 2,
	"3": 3, "three": 3, "third": 3, "c": 3, "iii": 3,
	"4": 4, "four": 4, "fourth": 4, "d": 4, "iv": 4,
	"5": 5, "five": 5, "fifth": 5, "e": 5, "v": 5,
	"6": 6, "six": 6, "sixth": 6, "f": 6, "vi": 6,
	"7": 7, "seven": 7, "seventh": 7, "g": 7, "vii": 7,
	"8": 8, "eight": 8, "eighth": 8, "h": 8, "viii": 8,
	"9": 9, "nine": 9, "ninth": 9, "ix": 9,
	"10": 10, "ten": 10, "tenth": 10, "j": 10, "x": 10,
	"11": 11, "eleven": 11, "k": 11, "xi": 11,
	"12": 12, "twelve": 12, "l": 12, "xii": 12,
	"13": 13, "thirteen": 13, "m": 13, "xiii": 13,
}

def draw_box_top(title="", width=52):
	if title:
		pad = width - len(title) - 4
		left = max(0, pad // 2)
		right = max(0, pad - left)
		print(f"{B}{C}┌{'─' * left}[ {W}{title}{C} ]{'─' * right}┐{R}")
	else:
		print(f"{B}{C}┌{'─' * width}┐{R}")

def draw_box_bottom(width=52):
	print(f"{B}{C}└{'─' * width}┘{R}")

def draw_box_row(text, width=52):
	visible = text
	for code in [str(C), str(G), str(Y), str(RD), str(M), str(W), str(B), str(R), "\033[0m", "\033[1m"]:
		visible = visible.replace(code, "")
	pad = max(0, width - len(visible) - 2)
	print(f"{B}{C}│{R} {B}{text}{R}{' ' * pad} {B}{C}│{R}")

def status_bar(version="1.0.0", author="MRX605"):
	print(f"{B}{M} ZipRex v{version} {C}{'─' * 22}{M} by {author} {R}")

def zip_status_panel(zip_path=None, enc=None, width=52):
	draw_box_top("TARGET", width)
	if not zip_path:
		draw_box_row(f"{Y}No ZIP loaded{R}")
	else:
		name = os.path.basename(zip_path)
		if len(name) > 36:
			name = name[:33] + "..."
		draw_box_row(f"{G}{name}{R}")
		draw_box_row(f"{Y}{enc or 'Unknown'}{R}  |  {RD}Locked{R}")
	draw_box_bottom(width)

def _render_menu(items, idx, version, author, zip_path, enc):
	os.system("cls" if os.name == "nt" else "clear")
	from .banner import BANNER
	print(BANNER)
	zip_status_panel(zip_path, enc)
	print()
	for i, item in enumerate(items):
		num = item.get("key", str(i + 1))
		name = item.get("name", "")
		if i == idx:
			print(f"  {B}{G}{ARROW} {num:>2}  {name}{R}")
		else:
			print(f"  {B}{W}  {num:>2}  {name}{R}")
	print()
	status_bar(version, author)
	print(f"  {B}{Y}W/S or Up/Down  |  Enter  |  type number{R}")

def select_menu(items, version="1.0.0", author="MRX605", zip_path=None, enc=None):
	idx = 0
	total = len(items)

	while True:
		_render_menu(items, idx, version, author, zip_path, enc)
		print(f"  {B}{C}{ARROW}{R} ", end="", flush=True)

		key = None
		try:
			key = _get_key()
		except KeyboardInterrupt:
			return {"action": "exit"}
		except Exception:
			key = None

		if key is None:
			try:
				line = input().strip()
			except EOFError:
				return None
			if not line:
				return items[idx]
			k = _norm(line)
			if k in ("w", "up", "k"):
				idx = (idx - 1) % total
				continue
			if k in ("s", "down", "j"):
				idx = (idx + 1) % total
				continue
			mapped = WORD_MAP.get(k)
			if mapped is not None:
				if mapped == 0:
					return {"action": "exit"}
				for item in items:
					if str(item.get("key", "")) == str(mapped):
						return item
				if 1 <= mapped <= total:
					return items[mapped - 1]
			for item in items:
				if k == str(item.get("key", "")).lower() or k == _norm(item.get("name", "")):
					return item
			continue

		if key == "UP" or key in ("w", "W", "k"):
			idx = (idx - 1) % total
			continue
		if key == "DOWN" or key in ("s", "S", "j"):
			idx = (idx + 1) % total
			continue
		if key == "ENTER":
			return items[idx]
		if key == "ESC":
			continue
		if key and len(key) == 1 and key.isdigit():
			try:
				line = key
				while True:
					nkey = _get_key()
					if nkey == "ENTER" or nkey is None:
						break
					if nkey == "BACK":
						line = line[:-1] if line else line
						continue
					if nkey and len(nkey) == 1 and nkey.isdigit():
						line += nkey
						continue
					if nkey in ("w", "W", "s", "S"):
						break
					break
				k = _norm(line)
				mapped = WORD_MAP.get(k)
				if mapped is not None:
					if mapped == 0:
						return {"action": "exit"}
					for item in items:
						if str(item.get("key", "")) == str(mapped):
							return item
					if 1 <= mapped <= total:
						return items[mapped - 1]
			except Exception:
				pass
			continue
		if key and len(key) == 1 and key.isalpha():
			k = key.lower()
			if k == "w":
				idx = (idx - 1) % total
			elif k == "s":
				idx = (idx + 1) % total
			continue

def confirm_yes_no(prompt="Continue?", default=True):
	choice = 0 if default else 1
	while True:
		y = f"{B}{G}{ARROW} [Y] Yes{R}" if choice == 0 else f"{B}{W}  [Y] Yes{R}"
		n = f"{B}{RD}{ARROW} [N] No{R}" if choice == 1 else f"{B}{W}  [N] No{R}"
		def_hint = "Y" if default else "N"
		print(f"\n  {B}{C}{prompt}{R}")
		print(f"  {y}     {n}")
		print(f"  {B}{Y}Left/Right  |  Enter  |  Y/N  |  default [{def_hint}]{R}")
		print(f"  {B}{C}{ARROW}{R} ", end="", flush=True)
		try:
			key = _get_key()
		except Exception:
			key = None
		if key is None:
			try:
				line = input().strip()
			except EOFError:
				return default
			k = _norm(line)
			if not k:
				return default
			if k in ("y", "yes", "1"):
				return True
			if k in ("n", "no", "0"):
				return False
			continue
		if key == "ENTER":
			return choice == 0
		if key == "LEFT" or key in ("h", "a"):
			choice = 0
			continue
		if key == "RIGHT" or key in ("l", "d"):
			choice = 1
			continue
		if key in ("y", "Y"):
			return True
		if key in ("n", "N"):
			return False

def ask_default(prompt, default=""):
	if default:
		print(f"  {B}{C}{prompt}{R} {B}{Y}[{default}]{R}")
	else:
		print(f"  {B}{C}{prompt}{R}")
	print(f"  {B}{C}{ARROW}{R} ", end="", flush=True)
	try:
		line = input().strip()
	except EOFError:
		return default
	return line if line else default

def pick_from_list(title, options, allow_custom=True, custom_label="Custom path..."):
	items = list(options)
	if allow_custom:
		items.append(custom_label)
	idx = 0
	while True:
		print()
		draw_box_top(title, 48)
		for i, opt in enumerate(items):
			label = os.path.basename(opt) if (isinstance(opt, str) and os.path.sep in opt) else opt
			if i == idx:
				draw_box_row(f"{G}{ARROW} {i+1}. {label}{R}")
			else:
				draw_box_row(f"  {i+1}. {label}")
		draw_box_bottom(48)
		print(f"  {B}{Y}W/S or Up/Down  |  Enter  |  number{R}")
		print(f"  {B}{C}{ARROW}{R} ", end="", flush=True)
		try:
			key = _get_key()
		except Exception:
			key = None
		if key is None:
			try:
				line = input().strip()
			except EOFError:
				return None
			if not line:
				chosen = items[idx]
				if allow_custom and chosen == custom_label:
					return ask_default("Enter path:", "")
				return chosen
			k = _norm(line)
			if k in ("w", "up"):
				idx = (idx - 1) % len(items)
				continue
			if k in ("s", "down"):
				idx = (idx + 1) % len(items)
				continue
			mapped = WORD_MAP.get(k)
			if mapped and 1 <= mapped <= len(items):
				chosen = items[mapped - 1]
				if allow_custom and chosen == custom_label:
					return ask_default("Enter path:", "")
				return chosen
			return line
		if key == "UP" or key in ("w", "W"):
			idx = (idx - 1) % len(items)
			continue
		if key == "DOWN" or key in ("s", "S"):
			idx = (idx + 1) % len(items)
			continue
		if key == "ENTER":
			chosen = items[idx]
			if allow_custom and chosen == custom_label:
				return ask_default("Enter path:", "")
			return chosen
		if key and key.isdigit():
			n = int(key)
			if 1 <= n <= len(items):
				chosen = items[n - 1]
				if allow_custom and chosen == custom_label:
					return ask_default("Enter path:", "")
				return chosen

def attack_panel(target, mode, total_hint="-", extra=None):
	print()
	draw_box_top("ATTACK READY", 52)
	draw_box_row(f"Target  : {os.path.basename(target)}")
	draw_box_row(f"Mode    : {mode}")
	draw_box_row(f"Scope   : {total_hint}")
	if extra:
		for k, v in extra.items():
			draw_box_row(f"{k:<8}: {v}")
	draw_box_bottom(52)
