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
from ..attacks.brute import ORDER_CHOICES, CASE_CHOICES
from ..utils.update import check_for_updates
from ..utils.wordlist_gen import generate_wordlist_from_hints
from ..utils.database import (
	get_last_zip, set_last_zip, get_last_wordlist, set_last_wordlist,
	get_recent_wordlists, get_recent_zips
)
from .banner import print_banner, build_banner
from .colors import Colors, info, success, warning, error
from .widgets import (
	select_menu, confirm_yes_no, confirm_collapse, ask_default, ask_choice, pick_from_list,
	attack_panel, zip_status_panel, status_bar, draw_box_top,
	draw_box_bottom, draw_box_row
)

WORKERS = max(1, (os.cpu_count() or 2))

ORDER_LABELS = ["Random (recommended)", "Ascending", "Descending", "Middle-out"]
CASE_LABELS = ["Lowercase (abc)", "Uppercase (ABC)", "Both cases (aA)"]
STYLE_CHOICES = ["letter_digit", "digit_letter", "mixed"]
STYLE_LABELS = ["Letters then digits (abc123)", "Digits then letters (123abc)", "Mixed (both orders)"]

SESSION = {
	"zip_path": None,
	"enc": None,
	"last_wordlist": None,
}

def _load_session():
	lz = get_last_zip()
	if lz and os.path.isfile(lz):
		SESSION["zip_path"] = lz
		try:
			enc, _ = detect_encryption(lz)
			if enc not in ("error", "empty", "none"):
				SESSION["enc"] = enc
		except Exception:
			pass
	lw = get_last_wordlist()
	if lw and os.path.isfile(lw):
		SESSION["last_wordlist"] = lw

_load_session()

MENU_ITEMS = [
	{"key": "1", "name": "Wordlist Attack", "action": "wordlist"},
	{"key": "2", "name": "Common Passwords", "action": "common"},
	{"key": "3", "name": "Hybrid Wordlist", "action": "hybrid"},
	{"key": "4", "name": "Generate Wordlist", "action": "genwl"},
	{"key": "5", "name": "Digit Brute-Force", "action": "digits"},
	{"key": "6", "name": "Letter Brute-Force", "action": "letters"},
	{"key": "7", "name": "Date Attack", "action": "dates"},
	{"key": "8", "name": "Pattern Attack", "action": "pattern"},
	{"key": "9", "name": "Letter + Digit", "action": "letdig"},
	{"key": "10", "name": "Name + Year", "action": "nameyear"},
	{"key": "11", "name": "Resume Attack", "action": "resume"},
	{"key": "12", "name": "Check Updates", "action": "update"},
	{"key": "13", "name": "About / Help", "action": "about"},
	{"key": "0", "name": "Exit", "action": "exit"},
]

def _find_local_wordlists():
	allow_names = {
		"generated_wordlist.txt", "common_extra.txt", "found_password.txt",
		"rockyou.txt", "password.txt", "passwords.txt", "wordlist.txt",
		"dict.txt", "dictionary.txt", "common.txt", "pass.txt",
	}
	allow_sub = ("wordlist", "rockyou", "password", "passlist", "dict", "hash")
	deny = {
		"requirements.txt", "readme.txt", "license.txt", "version",
		"setup.py", "changelog.txt", "notice.txt",
	}
	found = []
	for pattern in ["*.txt", "*wordlist*", "*rockyou*", "*pass*"]:
		found.extend(glob.glob(pattern))
	seen = set()
	out = []
	for f in found:
		base = os.path.basename(f).lower()
		if base in deny or base.startswith("requirements"):
			continue
		if not os.path.isfile(f):
			continue
		ok = base in allow_names or any(s in base for s in allow_sub)
		if not ok:
			continue
		if f not in seen:
			seen.add(f)
			out.append(f)
	if SESSION.get("last_wordlist") and os.path.isfile(SESSION["last_wordlist"]):
		if SESSION["last_wordlist"] not in out:
			out.insert(0, SESSION["last_wordlist"])
	for name in ("generated_wordlist.txt", "common_extra.txt"):
		if os.path.isfile(name) and name not in out:
			out.insert(0, name)
	for rw in get_recent_wordlists():
		if os.path.isfile(rw) and rw not in out:
			out.insert(0, rw)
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
	set_last_zip(path)
	info(f"Loaded · {enc} · {os.path.basename(path)}")
	return path, enc

def _pick_wordlist():
	locals_wl = _find_local_wordlists()
	if locals_wl:
		path = pick_from_list("WORDLIST", locals_wl, allow_custom=True)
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
	set_last_wordlist(path)
	return path

def _start_attack(mode_name, total_hint, run_fn, extra=None):
	path = SESSION.get("zip_path")
	enc = SESSION.get("enc")
	if not path:
		result = _pick_zip()
		if not result:
			return
		path, enc = result
	panel_lines = attack_panel(path, mode_name, total_hint, extra, workers=WORKERS)
	started = confirm_collapse(panel_lines, "Start attack?", default=True, summary=f"Starting {mode_name}")
	if not started:
		return
	engine = AttackEngine(path, enc, workers=WORKERS)
	print(f"\n  {Colors.Y}Ctrl+C to pause and save{Colors.RST}\n")
	run_fn(engine)

def show_about():
	os.system("cls" if os.name == "nt" else "clear")
	print(build_banner(SESSION.get("zip_path"), SESSION.get("enc")))
	draw_box_top("ABOUT", 52)
	draw_box_row(f"Tool     : {TOOL_NAME}")
	draw_box_row(f"Version  : {VERSION}")
	draw_box_row(f"Author   : {AUTHOR}")
	draw_box_row(f"Workers  : {WORKERS} parallel processes")
	draw_box_row("Tagline  : Forgot it? ZipRex gets it back.")
	draw_box_row("")
	draw_box_row("Wordlist · Common · Digit · Letter · Date")
	draw_box_row("Pattern · Name+Year · Hybrid · Resume")
	draw_box_row("AES + ZipCrypto · Auto-Update · Pause")
	draw_box_row("Order modes: random · asc · desc · middle")
	draw_box_row("")
	draw_box_row(f"GitHub   : github.com/{GITHUB_REPO}")
	draw_box_bottom(52)
	status_bar(VERSION, AUTHOR, WORKERS)
	ask_default("Press Enter to return", "")

def main_menu():
	while True:
		choice = select_menu(
			MENU_ITEMS,
			version=VERSION,
			author=AUTHOR,
			zip_path=SESSION.get("zip_path"),
			enc=SESSION.get("enc"),
			workers=WORKERS,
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
			engine = AttackEngine(path, enc, workers=WORKERS)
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
			_start_attack("Common then Deeper", "built-in common list" + (f" + {os.path.basename(wl)}" if wl else ""),
						  lambda eng: common_then_deeper(eng, wl))
		elif action == "digits":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			try:
				length = int(ask_default("Digit length:", "4"))
				if length < 1 or length > 10:
					error("Length must be 1-10")
				else:
					order = ask_choice("Search order:", list(ORDER_CHOICES), "random", ORDER_LABELS)
					total = 10 ** length
					_start_attack("Digit Brute-Force", f"{total:,} candidates (len={length})",
								  lambda eng: digit_bruteforce(eng, length, order),
								  extra={"Order": order})
			except ValueError:
				error("Invalid number")
		elif action == "letters":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			try:
				length = int(ask_default("Letter length:", "3"))
				case = ask_choice("Letter case:", list(CASE_CHOICES), "both", CASE_LABELS)
				order = ask_choice("Search order:", list(ORDER_CHOICES), "random", ORDER_LABELS)
				_start_attack("Letter Brute-Force", f"len={length} case={case}",
							  lambda eng: letter_bruteforce(eng, length, case, order),
							  extra={"Order": order})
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
				_start_attack("Date Attack", f"{ys} -> {ye}",
							  lambda eng: date_attack(eng, ys, ye))
			except ValueError:
				error("Invalid year")
		elif action == "pattern":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			print(f"  {Colors.C}?d=digit  ?l=lower  ?u=upper  ?a=letter  ?s=symbol{Colors.RST}")
			print(f"  {Colors.Y}Example: ?l?l?l?d?d?d  or  pass?d?d{Colors.RST}")
			pat = ask_default("Pattern:", "?l?l?l?d?d?d")
			if pat:
				_start_attack("Pattern Attack", pat,
							  lambda eng: pattern_attack(eng, pat))
		elif action == "letdig":
			result = _pick_zip()
			if not result:
				ask_default("Press Enter", "")
				continue
			style = ask_choice("Style:", STYLE_CHOICES, "letter_digit", STYLE_LABELS)
			try:
				ll = int(ask_default("Letter count:", "3"))
				ld = int(ask_default("Digit count:", "3"))
				case = ask_choice("Letter case:", list(CASE_CHOICES), "lower", CASE_LABELS)
				order = ask_choice("Search order:", list(ORDER_CHOICES), "random", ORDER_LABELS)
				_start_attack("Letter + Digit", f"{style} L={ll} D={ld}",
							  lambda eng: letter_digit_combo(eng, style, ll, ld, case, order),
							  extra={"Case": case, "Order": order})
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
				_start_attack("Name + Year", f"{name} · {ys}-{ye}",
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
