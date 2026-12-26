import os
import sys
import tty
import termios
import select
from .colors import Colors

def _get_key():
	fd = sys.stdin.fileno()
	old = termios.tcgetattr(fd)
	try:
		tty.setraw(fd)
		ch = sys.stdin.read(1)
		if ch == "\x1b":
			if select.select([sys.stdin], [], [], 0.08)[0]:
				ch2 = sys.stdin.read(1)
				if ch2 == "[" and select.select([sys.stdin], [], [], 0.08)[0]:
					ch3 = sys.stdin.read(1)
					return "UP" if ch3 == "A" else "DOWN" if ch3 == "B" else "RIGHT" if ch3 == "C" else "LEFT" if ch3 == "D" else ch + ch2 + ch3
				return ch + ch2
			return "ESC"
		if ch in ("\r", "\n"):
			return "ENTER"
		if ch == "\x03":
			raise KeyboardInterrupt
		return ch
	finally:
		termios.tcsetattr(fd, termios.TCSADRAIN, old)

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

def draw_line(char="─", width=56, color=Colors.C):
	print(f"{color}{char * width}{Colors.RST}")

def draw_box_top(title="", width=56):
	if title:
		pad = width - len(title) - 4
		left = max(0, pad // 2)
		right = max(0, pad - left)
		print(f"{Colors.C}┌{'─' * left}[ {Colors.BR}{Colors.W}{title}{Colors.RST}{Colors.C} ]{'─' * right}┐{Colors.RST}")
	else:
		print(f"{Colors.C}┌{'─' * width}┐{Colors.RST}")

def draw_box_bottom(width=56):
	print(f"{Colors.C}└{'─' * width}┘{Colors.RST}")

def draw_box_row(text, width=56, color=Colors.W):
	visible = text
	for code in [Colors.C, Colors.G, Colors.Y, Colors.R, Colors.M, Colors.B, Colors.W, Colors.RST, Colors.BR]:
		visible = visible.replace(str(code), "")
	pad = max(0, width - len(visible) - 2)
	print(f"{Colors.C}│{Colors.RST} {color}{text}{Colors.RST}{' ' * pad} {Colors.C}│{Colors.RST}")

def status_bar(version="1.0.0", author="MRX605", hint=""):
	w = 56
	left = f" ZipRex v{version} "
	right = f" by {author} "
	mid = hint if hint else ""
	space = max(1, w - len(left) - len(right) - len(mid))
	print(f"{Colors.M}{Colors.BR}{left}{Colors.RST}{Colors.C}{'─' * (space // 2)}{mid}{'─' * (space - space // 2)}{Colors.RST}{Colors.M}{Colors.BR}{right}{Colors.RST}")

def zip_status_panel(zip_path=None, enc=None, width=56):
	draw_box_top(" TARGET ", width)
	if not zip_path:
		draw_box_row(f"{Colors.Y}●{Colors.RST}  No ZIP loaded", width)
		draw_box_row("   Pick an attack to load a file", width, Colors.W)
	else:
		name = os.path.basename(zip_path)
		if len(name) > 40:
			name = name[:37] + "..."
		draw_box_row(f"{Colors.G}●{Colors.RST}  {Colors.BR}{name}{Colors.RST}", width)
		enc_label = enc or "Unknown"
		draw_box_row(f"   Encryption : {Colors.Y}{enc_label}{Colors.RST}  |  Status : {Colors.R}Locked{Colors.RST}", width)
	draw_box_bottom(width)

def _render_menu(sections, flat, idx, version, author, zip_path, enc):
	os.system("cls" if os.name == "nt" else "clear")
	from .banner import BANNER
	print(BANNER)
	zip_status_panel(zip_path, enc)
	print()
	current_sec = None
	for i, (sec, item) in enumerate(flat):
		if sec != current_sec:
			current_sec = sec
			print(f"  {Colors.C}{Colors.BR}[ {sec} ]{Colors.RST}")
			print()
		num = item.get("key", str(i + 1))
		icon = item.get("icon", "•")
		name = item.get("name", "")
		desc = item.get("desc", "")
		if i == idx:
			print(f"  {Colors.G}{Colors.BR}▶ {num:>2}  {icon}  {name}{Colors.RST}")
			print(f"      {Colors.C}{desc}{Colors.RST}")
		else:
			print(f"    {Colors.W}{num:>2}  {icon}  {name}{Colors.RST}")
			print(f"      {desc}")
		print()
	print()
	status_bar(version, author, "")
	print(f"  {Colors.Y}↑↓ / W S  move    Enter select    type 1-13 or word{Colors.RST}")

def select_menu(sections, version="1.0.0", author="MRX605", zip_path=None, enc=None):
	flat = []
	for sec_title, items in sections:
		for item in items:
			flat.append((sec_title, item))
	idx = 0
	total = len(flat)
	typed = ""

	while True:
		_render_menu(sections, flat, idx, version, author, zip_path, enc)
		if typed:
			print(f"  {Colors.C}>{Colors.RST} {typed}", flush=True)
		else:
			print(f"  {Colors.C}>{Colors.RST} ", end="", flush=True)

		try:
			key = _get_key()
		except KeyboardInterrupt:
			return {"action": "exit"}
		except Exception:
			try:
				line = input().strip()
			except EOFError:
				return None
			key = None
			typed = line
			if not typed:
				return flat[idx][1]
			k = _norm(typed)
			mapped = WORD_MAP.get(k)
			if mapped is not None:
				if mapped == 0:
					return {"action": "exit"}
				for i, (_, item) in enumerate(flat):
					if str(item.get("key", "")) == str(mapped):
						return item
				if 1 <= mapped <= total:
					return flat[mapped - 1][1]
			for i, (_, item) in enumerate(flat):
				if k == str(item.get("key", "")).lower() or k == _norm(item.get("name", "")):
					return item
			typed = ""
			continue

		if key == "UP" or key in ("w", "W", "k"):
			idx = (idx - 1) % total
			typed = ""
			continue
		if key == "DOWN" or key in ("s", "S", "j"):
			idx = (idx + 1) % total
			typed = ""
			continue
		if key == "ENTER":
			if typed:
				k = _norm(typed)
				mapped = WORD_MAP.get(k)
				if mapped is not None:
					if mapped == 0:
						return {"action": "exit"}
					for i, (_, item) in enumerate(flat):
						if str(item.get("key", "")) == str(mapped):
							return item
					if 1 <= mapped <= total:
						return flat[mapped - 1][1]
				for i, (_, item) in enumerate(flat):
					if k == str(item.get("key", "")).lower() or k == _norm(item.get("name", "")):
						return item
				typed = ""
				continue
			return flat[idx][1]
		if key == "ESC":
			typed = ""
			continue
		if key and len(key) == 1 and key.isprintable():
			typed += key
			continue
		if key in ("\x7f", "\b") and typed:
			typed = typed[:-1]
			continue

def confirm_yes_no(prompt="Continue?", default=True):
	choice = 0 if default else 1
	while True:
		y_style = f"{Colors.G}{Colors.BR}▶ [Y] Yes{Colors.RST}" if choice == 0 else f"  {Colors.W}[Y] Yes{Colors.RST}"
		n_style = f"{Colors.R}{Colors.BR}▶ [N] No{Colors.RST}" if choice == 1 else f"  {Colors.W}[N] No{Colors.RST}"
		def_hint = "Y" if default else "N"
		print(f"\n  {Colors.C}{prompt}{Colors.RST}")
		print(f"  {y_style}     {n_style}")
		print(f"  {Colors.Y}← → move · Enter confirm · or type Y/N · default [{def_hint}]{Colors.RST}")
		print(f"  {Colors.C}>{Colors.RST} ", end="", flush=True)
		try:
			key = _get_key()
		except Exception:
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
		if key == "LEFT" or key in ("y", "Y", "h", "a"):
			if key in ("y", "Y"):
				return True
			choice = 0
			continue
		if key == "RIGHT" or key in ("n", "N", "l", "d"):
			if key in ("n", "N"):
				return False
			choice = 1
			continue
		if key in ("y", "Y"):
			return True
		if key in ("n", "N"):
			return False

def ask_default(prompt, default=""):
	if default:
		print(f"  {Colors.C}{prompt}{Colors.RST} {Colors.Y}[{default}]{Colors.RST}")
	else:
		print(f"  {Colors.C}{prompt}{Colors.RST}")
	print(f"  {Colors.C}>{Colors.RST} ", end="", flush=True)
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
		draw_box_top(title, 50)
		for i, opt in enumerate(items):
			label = os.path.basename(opt) if (isinstance(opt, str) and os.path.sep in opt) else opt
			if i == idx:
				draw_box_row(f"{Colors.G}▶ {i+1}. {label}{Colors.RST}", 50)
			else:
				draw_box_row(f"  {i+1}. {label}", 50)
		draw_box_bottom(50)
		print(f"  {Colors.Y}↑↓ / W S · number · Enter{Colors.RST}")
		print(f"  {Colors.C}>{Colors.RST} ", end="", flush=True)
		try:
			key = _get_key()
		except Exception:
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

def attack_panel(target, mode, total_hint="—", extra=None):
	print()
	draw_box_top(" ATTACK READY ", 56)
	draw_box_row(f"Target  : {Colors.BR}{os.path.basename(target)}{Colors.RST}", 56)
	draw_box_row(f"Mode    : {Colors.Y}{mode}{Colors.RST}", 56)
	draw_box_row(f"Scope   : {Colors.C}{total_hint}{Colors.RST}", 56)
	if extra:
		for k, v in extra.items():
			draw_box_row(f"{k:<8}: {v}", 56)
	draw_box_bottom(56)
