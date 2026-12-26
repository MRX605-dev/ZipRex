import os
import sys
import glob
from ..constants import VERSION, AUTHOR, TOOL_NAME, GITHUB_REPO
from ..core import AttackEngine, detect_encryption
from ..attacks import (
	wordlist_attack, common_then_deeper, hybrid_wordlist,
	digit_bruteforce, letter_bruteforce, letter_digit_combo,
	pattern_attack, date_attack, name_year_combo, resume_attack
)
from ..utils.update import check_for_updates
from ..utils.wordlist_gen import generate_wordlist_from_hints
from .banner import print_banner, BANNER
from .colors import Colors, info, success, warning, error
from .widgets import (
	select_menu, confirm_yes_no, ask_default, pick_from_list,
	attack_panel, zip_status_panel, status_bar, draw_box_top,
	draw_box_bottom, draw_box_row
)

SESSION = {
	"zip_path": None,
	"enc": None,
	"last_wordlist": None,
}

def _find_local_wordlists():
	found = []
	for pattern in ["*.txt", "wordlist*.txt", "pass*.txt", "*rockyou*", "common*.txt"]:
		found.extend(glob.glob(pattern))
	seen = set()
	out = []
	for f in found:
		if f not in seen and os.path.isfile(f):
			seen.add(f)
			out.append(f)
	if SESSION.get("last_wordlist") and os.path.isfile(SESSION["last_wordlist"]):
		if SESSION["last_wordlist"] not in out:
			out.insert(0, SESSION["last_wordlist"])
	return out[:12]

def _pick_zip():
	default = SESSION.get("zip_path") or ""
	hint = f" [Enter = {os.path.basename(default)}]" if default and os.path.isfile(default) else ""
	path = ask_default(f"ZIP file path{hint}:", default)
	path = path.strip().strip('"').strip("'")
	if not path or not os.path.isfile(path):
		error("File not found.")
		return None
	enc, info_list = detect_encryption(path)
	if enc == "none":
		success("This ZIP is NOT password protected.")
		return None
	if enc == "error":
		error(f"Could not open ZIP: {info_list}")
		return None
	if enc == "empty":
		warning("ZIP appears empty.")
		return None
	SESSION["zip_path"] = path
	SESSION["enc"] = enc
	info(f"Loaded · {Colors.Y}{enc}{Colors.RST} · {os.path.basename(path)}")
	return path, enc

def _pick_wordlist():
	locals_wl = _find_local_wordlists()
	if locals_wl:
		path = pick_from_list(" WORDLIST ", locals_wl, allow_custom=True)
	else:
		default = SESSION.get("last_wordlist") or ""
		path = ask_default("Wordlist path:", default)
	if not path:
		return None
	path = path.strip().strip('"').strip("'")
	if not os.path.isfile(path):
		error("Wordlist not found.")
		return None
	SESSION["last_wordlist"] = path
	return path

def _start_attack(mode_name, total_hint, run_fn, extra=None):
	path = SESSION.get("zip_path")
	enc = SESSION.get("enc")
	if not path:
		result = _pick_zip()
		if not result:
			return
		path, enc = result
	attack_panel(path, mode_name, total_hint, extra)
	if not confirm_yes_no("Start attack?", default=True):
		info("Cancelled.")
		return
	engine = AttackEngine(path, enc)
	print(f"\n  {Colors.Y}Ctrl+C to pause & save progress{Colors.RST}\n")
	run_fn(engine)

def show_about():
	os.system("cls" if os.name == "nt" else "clear")
	print(BANNER)
	draw_box_top(" ABOUT ZipRex ", 56)
	draw_box_row(f"Tool     : {TOOL_NAME}", 56)
	draw_box_row(f"Version  : {VERSION}", 56)
	draw_box_row(f"Author   : {AUTHOR}", 56)
	draw_box_row(f"Tagline  : Forgot it? ZipRex gets it back.", 56)
	draw_box_row("", 56)
	draw_box_row("Wordlist · Common · Digit · Letter · Date", 56)
	draw_box_row("Pattern · Name+Year · Hybrid · Resume", 56)
	draw_box_row("AES + ZipCrypto · Auto-Update · Pause", 56)
	draw_box_row("", 56)
	draw_box_row(f"GitHub   : github.com/{GITHUB_REPO}", 56)
	draw_box_bottom(56)
	status_bar(VERSION, AUTHOR)
	ask_default("Press Enter to return", "")

def main_menu():
	sections = [
		("QUICK ATTACKS", [
			{"key": "1", "icon": "📖", "name": "Wordlist Attack", "desc": "Try passwords from your list", "action": "wordlist"},
			{"key": "2", "icon": "⚡", "name": "Common Passwords", "desc": "Top common list first, then deeper", "action": "common"},
			{"key": "3", "icon": "🔢", "name": "Digit Brute-Force", "desc": "0000–9999 by length you choose", "action": "digits"},
		]),
		("SMART ATTACKS", [
			{"key": "4", "icon": "🔤", "name": "Letter Brute-Force", "desc": "aaaa–zzzz / AAAA–ZZZZ", "action": "letters"},
			{"key": "5", "icon": "📅", "name": "Date Attack", "desc": "All dates in a year range", "action": "dates"},
			{"key": "6", "icon": "🎭", "name": "Pattern Attack", "desc": "Mask: ?d ?l ?u ?a ?s", "action": "pattern"},
			{"key": "7", "icon": "🔀", "name": "Letter + Digit", "desc": "aaa000 · 000aaa · mixed", "action": "letdig"},
			{"key": "8", "icon": "👤", "name": "Name + Year", "desc": "mrx2000 · 2000mrx · variants", "action": "nameyear"},
		]),
		("ADVANCED", [
			{"key": "9", "icon": "🧬", "name": "Hybrid Wordlist", "desc": "Words + numbers / symbols", "action": "hybrid"},
			{"key": "10", "icon": "🛠️", "name": "Generate Wordlist", "desc": "Build list from your hints", "action": "genwl"},
			{"key": "11", "icon": "▶️", "name": "Resume Attack", "desc": "Continue from last Ctrl+C save", "action": "resume"},
		]),
		("SYSTEM", [
			{"key": "12", "icon": "🔄", "name": "Check Updates", "desc": "Pull latest from GitHub", "action": "update"},
			{"key": "13", "icon": "ℹ️", "name": "About / Help", "desc": "Version, features, credits", "action": "about"},
			{"key": "0", "icon": "🚪", "name": "Exit", "desc": "Leave ZipRex", "action": "exit"},
		]),
	]

	while True:
		choice = select_menu(
			sections,
			version=VERSION,
			author=AUTHOR,
			zip_path=SESSION.get("zip_path"),
			enc=SESSION.get("enc"),
		)
		if not choice or choice.get("action") == "exit":
			info("Goodbye.")
			sys.exit(0)

		action = choice.get("action")

		if action == "about":
			show_about()
			continue
		if action == "update":
			check_for_updates()
			ask_default("Press Enter to continue", "")
			continue
		if action == "genwl":
			hints = ask_default("Hints (comma separated):", "")
			hint_list = [h.strip() for h in hints.split(",") if h.strip()]
			if hint_list:
				out = ask_default("Output file:", "generated_wordlist.txt")
				generate_wordlist_from_hints(hint_list, out)
			ask_default("Press Enter to continue", "")
			continue
		if action == "resume":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			path, enc = result
			engine = AttackEngine(path, enc)
			if confirm_yes_no("Resume previous attack?", default=True):
				resume_attack(engine)
			ask_default("Press Enter to continue", "")
			continue

		if action == "wordlist":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			wl = _pick_wordlist()
			if not wl:
				ask_default("Press Enter", "")
				continue
			_start_attack("Wordlist Attack", f"file: {os.path.basename(wl)}",
						  lambda eng: wordlist_attack(eng, wl))
		elif action == "common":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			wl = None
			if confirm_yes_no("Add a deeper wordlist after common?", default=False):
				wl = _pick_wordlist()
			_start_attack("Common → Deeper", "built-in common list" + (f" + {os.path.basename(wl)}" if wl else ""),
						  lambda eng: common_then_deeper(eng, wl))
		elif action == "digits":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			try:
				length = int(ask_default("Digit length:", "4"))
				if length < 1 or length > 10:
					error("Length must be 1–10")
				else:
					total = 10 ** length
					_start_attack("Digit Brute-Force", f"{total:,} candidates (len={length})",
								  lambda eng: digit_bruteforce(eng, length))
			except ValueError:
				error("Invalid number")
		elif action == "letters":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			try:
				length = int(ask_default("Letter length:", "3"))
				case = ask_default("Case (lower/upper/both):", "both").lower()
				if case not in ("lower", "upper", "both"):
					case = "both"
				_start_attack("Letter Brute-Force", f"len={length} case={case}",
							  lambda eng: letter_bruteforce(eng, length, case))
			except ValueError:
				error("Invalid number")
		elif action == "dates":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			try:
				ys = int(ask_default("Start year:", "2000"))
				ye = int(ask_default("End year:", "2026"))
				_start_attack("Date Attack", f"{ys} → {ye}",
							  lambda eng: date_attack(eng, ys, ye))
			except ValueError:
				error("Invalid year")
		elif action == "pattern":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			print(f"  {Colors.C}?d{Colors.RST}=digit  {Colors.C}?l{Colors.RST}=lower  {Colors.C}?u{Colors.RST}=upper  {Colors.C}?a{Colors.RST}=letter  {Colors.C}?s{Colors.RST}=symbol")
			print(f"  Example: {Colors.Y}?l?l?l?d?d?d{Colors.RST}  or  {Colors.Y}pass?d?d{Colors.RST}")
			pat = ask_default("Pattern:", "?l?l?l?d?d?d")
			if pat:
				_start_attack("Pattern Attack", pat,
							  lambda eng: pattern_attack(eng, pat))
		elif action == "letdig":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			style = ask_default("Style (letter_digit/digit_letter/mixed):", "letter_digit")
			try:
				ll = int(ask_default("Letter count:", "3"))
				ld = int(ask_default("Digit count:", "3"))
				_start_attack("Letter + Digit", f"{style} L={ll} D={ld}",
							  lambda eng: letter_digit_combo(eng, style, ll, ld))
			except ValueError:
				error("Invalid numbers")
		elif action == "nameyear":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			name = ask_default("Name / base word:", "mrx")
			try:
				ys = int(ask_default("Start year:", "2000"))
				ye = int(ask_default("End year:", "2026"))
				_start_attack("Name + Year", f"{name} · {ys}–{ye}",
							  lambda eng: name_year_combo(eng, name, ys, ye))
			except ValueError:
				error("Invalid year")
		elif action == "hybrid":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			wl = _pick_wordlist()
			if not wl:
				ask_default("Press Enter", "")
				continue
			try:
				digs = int(ask_default("Append digit length:", "2"))
			except ValueError:
				digs = 2
			sym = confirm_yes_no("Also append symbols?", default=False)
			_start_attack("Hybrid Wordlist", f"{os.path.basename(wl)} + digits={digs}",
						  lambda eng: hybrid_wordlist(eng, wl, digs, sym))

		ask_default("\nPress Enter to return to menu", "")
