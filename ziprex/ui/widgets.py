import os
import sys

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
PROMPT = f"{B}{G}ziprex {ARROW}{R} "
STRIP_CODES = [str(C), str(G), str(Y), str(RD), str(M), str(W), str(B), str(R), "\033[0m", "\033[1m"]

def _norm(s):
	return (s or "").strip().lower()

def _print_prompt():
	print(f"  {PROMPT}", end="", flush=True)

def _read_line(default=""):
	try:
		line = input()
	except (EOFError, KeyboardInterrupt):
		return default
	return line.strip()

def _collapse(n_lines, summary):
	sys.stdout.write(f"\x1b[{max(0, n_lines)}A\x1b[0J")
	print(summary)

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

def _visible_len(text):
	v = text
	for code in STRIP_CODES:
		v = v.replace(code, "")
	return len(v)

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

def draw_box_divider(width=52):
	print(f"{B}{C}├{'─' * width}┤{R}")

def draw_box_row(text, width=52):
	visible = _visible_len(text)
	pad = max(0, width - visible - 2)
	print(f"{B}{C}│{R} {B}{text}{R}{' ' * pad} {B}{C}│{R}")

def status_bar(version="1.0.0", author="MRX605", workers=None):
	w = f"  {C}·{R} {B}{G}{workers} workers{R}" if workers else ""
	print(f"{B}{M} ZipRex v{version} {C}{'─' * 18}{M} by {author}{w} {R}")

def draw_dashboard_panel(version, author, cores, zip_path=None, enc=None, width=48):
	draw_box_top("", width)
	draw_box_row(f"{B}{M}PASSWORD RECOVERY ENGINE{R}", width)
	draw_box_row(f"{Y}v{version}{R}  {C}·{R}  {W}by {author}{R}  {C}·{R}  {G}{cores} cores{R}", width)
	draw_box_divider(width)
	if not zip_path:
		draw_box_row(f"{Y}No ZIP loaded{R}", width)
	else:
		name = os.path.basename(zip_path)
		if len(name) > 36:
			name = name[:33] + "..."
		draw_box_row(f"{G}{name}{R}", width)
		draw_box_row(f"{Y}{enc or 'Unknown'}{R}  {C}·{R}  {RD}Locked{R}", width)
	draw_box_bottom(width)

def zip_status_panel(zip_path=None, enc=None, width=52):
	draw_box_top("TARGET", width)
	if not zip_path:
		draw_box_row(f"{Y}No ZIP loaded{R}")
	else:
		name = os.path.basename(zip_path)
		if len(name) > 36:
			name = name[:33] + "..."
		draw_box_row(f"{G}{name}{R}")
		draw_box_row(f"{Y}{enc or 'Unknown'}{R}  {C}·{R}  {RD}Locked{R}")
	draw_box_bottom(width)

MENU_GROUPS = [
	("DICTIONARY ATTACKS", ("1", "2", "3", "4")),
	("BRUTE-FORCE ATTACKS", ("5", "6", "7", "8", "9", "10")),
	("SESSION & UTILITIES", ("11", "12", "13")),
]

def select_menu(items, version="1.0.0", author="MRX605", zip_path=None, enc=None, workers=None, cores=None):
	os.system("cls" if os.name == "nt" else "clear")
	from .banner import LOGO
	print(LOGO)
	draw_dashboard_panel(version, author, cores or workers or 1, zip_path, enc)
	by_key = {str(i.get("key")): i for i in items}
	print()
	for title, keys in MENU_GROUPS:
		print(f"  {B}{M}{title}{R}")
		for k in keys:
			item = by_key.get(k)
			if not item:
				continue
			print(f"  {B}{C}{k:>2}{R}  {B}{W}{item.get('name', '')}{R}")
		print()
	exit_item = by_key.get("0")
	if exit_item:
		print(f"  {B}{RD}{'0':>2}{R}  {B}{W}{exit_item.get('name', '')}{R}\n")
	status_bar(version, author, workers)
	print(f"  {B}{Y}Type a number then Enter{R}")
	_print_prompt()

	line = _read_line()
	if not line:
		return items[0] if items else {"action": "exit"}

	k = _norm(line)
	mapped = WORD_MAP.get(k)
	if mapped is not None:
		if mapped == 0:
			return {"action": "exit"}
		for item in items:
			if str(item.get("key", "")) == str(mapped):
				return item
	for item in items:
		if k == str(item.get("key", "")).lower() or k == _norm(item.get("name", "")):
			return item
	try:
		n = int(k)
		if n == 0:
			return {"action": "exit"}
		for item in items:
			if str(item.get("key", "")) == str(n):
				return item
	except ValueError:
		pass
	return None

def confirm_yes_no(prompt="Continue?", default=True):
	def_hint = "Y" if default else "N"
	print(f"\n  {B}{C}{prompt}{R} {B}{Y}[Y/N] default [{def_hint}]{R}")
	_print_prompt()
	line = _read_line()
	k = _norm(line)
	if k in ("y", "yes", "1"):
		result = True
	elif k in ("n", "no", "0"):
		result = False
	else:
		result = default
	_collapse(3, f"  {B}{G}✔{R} {W}{prompt}{R} {B}{Y}{'Yes' if result else 'No'}{R}")
	return result

def confirm_collapse(prior_lines, prompt="Continue?", default=True, summary=None):
	def_hint = "Y" if default else "N"
	print(f"\n  {B}{C}{prompt}{R} {B}{Y}[Y/N] default [{def_hint}]{R}")
	_print_prompt()
	line = _read_line()
	k = _norm(line)
	if k in ("y", "yes", "1"):
		result = True
	elif k in ("n", "no", "0"):
		result = False
	else:
		result = default
	label = summary if summary else prompt
	if result:
		_collapse(prior_lines + 3, f"  {B}{G}▶{R} {W}{label}{R}")
	else:
		_collapse(prior_lines + 3, f"  {B}{RD}✕{R} {W}Cancelled{R}")
	return result

def ask_default(prompt, default=""):
	if default:
		print(f"  {B}{C}{prompt}{R} {B}{Y}[{default}]{R}")
	else:
		print(f"  {B}{C}{prompt}{R}")
	_print_prompt()
	line = _read_line(default)
	result = line if line else default
	_collapse(2, f"  {B}{G}✔{R} {W}{prompt}{R} {B}{Y}{result}{R}")
	return result

def ask_choice(prompt, choices, default=None, labels=None):
	default = default if default in choices else choices[0]
	default_index = choices.index(default)
	print(f"\n  {B}{C}{prompt}{R}")
	for i, c in enumerate(choices):
		label = labels[i] if labels and i < len(labels) else c
		tag = f"  {B}{Y}(default){R}" if i == default_index else ""
		print(f"  {B}{C}{i + 1:>2}{R}  {B}{W}{label}{R}{tag}")
	_print_prompt()
	line = _read_line()
	k = _norm(line)
	result = default
	if not line:
		result = default
	else:
		try:
			n = int(k)
			if 1 <= n <= len(choices):
				result = choices[n - 1]
		except ValueError:
			for c in choices:
				if k == c.lower():
					result = c
	chosen_index = choices.index(result) if result in choices else default_index
	shown = labels[chosen_index] if labels and chosen_index < len(labels) else result
	total_lines = 2 + len(choices) + 1
	_collapse(total_lines, f"  {B}{G}✔{R} {W}{prompt}{R} {B}{Y}{shown}{R}")
	return result

def pick_from_list(title, options, allow_custom=True, custom_label="Custom path..."):
	items = list(options)
	if allow_custom:
		items.append(custom_label)
	print()
	draw_box_top(title, 48)
	for i, opt in enumerate(items):
		label = os.path.basename(opt) if (isinstance(opt, str) and os.path.sep in opt) else opt
		draw_box_row(f"{i+1}. {label}")
	draw_box_bottom(48)
	print(f"  {B}{Y}Type number then Enter{R}")
	_print_prompt()
	line = _read_line()
	k = _norm(line)
	chosen = None
	mapped = WORD_MAP.get(k)
	if not line:
		chosen = items[0] if items else None
	elif mapped and 1 <= mapped <= len(items):
		chosen = items[mapped - 1]
	else:
		try:
			n = int(k)
			if 1 <= n <= len(items):
				chosen = items[n - 1]
		except ValueError:
			if line and line != custom_label:
				chosen = line
	total_lines = 1 + 1 + len(items) + 1 + 1 + 1
	if allow_custom and chosen == custom_label:
		_collapse(total_lines, f"  {B}{G}✔{R} {W}{title}{R}")
		return ask_default("Enter path:", "")
	shown = os.path.basename(chosen) if (chosen and isinstance(chosen, str) and os.path.sep in chosen) else chosen
	_collapse(total_lines, f"  {B}{G}✔{R} {W}{title}{R} {B}{Y}{shown}{R}")
	return chosen

def attack_panel(target, mode, total_hint="-", extra=None, workers=None):
	print()
	lines = 1
	draw_box_top("ATTACK READY", 52)
	lines += 1
	draw_box_row(f"Target   : {os.path.basename(target)}")
	draw_box_row(f"Mode     : {mode}")
	draw_box_row(f"Scope    : {total_hint}")
	lines += 3
	if workers:
		draw_box_row(f"Workers  : {workers} parallel processes")
		lines += 1
	if extra:
		for k, v in extra.items():
			draw_box_row(f"{k:<9}: {v}")
			lines += 1
	draw_box_bottom(52)
	lines += 1
	return lines
