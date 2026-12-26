#!/usr/bin/env python3
import os
import sys
import time
import json
import itertools
import string
import hashlib
import platform
import signal
from datetime import datetime, timedelta
from pathlib import Path

try:
	import pyzipper
except ImportError:
	print("\033[91m[!] pyzipper not found. Install with: pip install pyzipper\033[0m")
	sys.exit(1)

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

try:
	import requests
except ImportError:
	requests = None

try:
	from tqdm import tqdm
except ImportError:
	tqdm = None

VERSION = "1.0.0"
AUTHOR = "MRX605"
TOOL_NAME = "ZipRex"
GITHUB_REPO = "MRX605-dev/ZipRex"
GITHUB_RAW = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main"
STATE_FILE = ".ziprex_state.json"
FOUND_FILE = "found_password.txt"
CONFIG_FILE = ".ziprex_config.json"
DISCLAIMER_ACCEPTED = False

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

COMMON_PASSWORDS = [
	"123456", "password", "12345678", "qwerty", "123456789", "12345", "1234",
	"111111", "1234567", "dragon", "123123", "baseball", "abc123", "football",
	"monkey", "letmein", "shadow", "master", "666666", "qwertyuiop", "123321",
	"mustang", "1234567890", "michael", "654321", "superman", "1qaz2wsx",
	"7777777", "121212", "000000", "qazwsx", "123qwe", "killer", "trustno1",
	"jordan", "jennifer", "zxcvbnm", "asdfgh", "hunter", "buster", "soccer",
	"harley", "batman", "andrew", "tigger", "sunshine", "iloveyou", "2000",
	"charlie", "robert", "thomas", "hockey", "ranger", "daniel", "starwars",
	"klaster", "112233", "george", "computer", "michelle", "jessica", "pepper",
	"1111", "zxcvbn", "555555", "11111111", "131313", "freedom", "777777",
	"pass", "maggie", "159753", "aaaaaa", "ginger", "princess", "joshua",
	"cheese", "amanda", "summer", "love", "nicole", "chelsea", "biteme",
	"matthew", "access", "yankees", "987654321", "dallas", "austin", "thunder",
	"taylor", "matrix", "mobilemail", "mom", "monitor", "monitoring", "montana",
	"moon", "moscow", "password1", "Password1", "admin", "root", "toor",
	"passw0rd", "p@ssw0rd", "welcome", "login", "hello", "whatever", "qwerty123"
]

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

def clear():
	os.system("cls" if os.name == "nt" else "clear")

def print_banner():
	clear()
	print(BANNER)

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

def load_config():
	if os.path.exists(CONFIG_FILE):
		try:
			with open(CONFIG_FILE, "r") as f:
				return json.load(f)
		except Exception:
			pass
	return {}

def save_config(cfg):
	with open(CONFIG_FILE, "w") as f:
		json.dump(cfg, f, indent=2)

def check_disclaimer():
	cfg = load_config()
	if cfg.get("disclaimer_accepted"):
		return True
	print_banner()
	print(f"{Colors.Y}{Colors.BR}{'='*60}{Colors.RST}")
	print(f"{Colors.Y}  LEGAL & ETHICAL NOTICE{Colors.RST}")
	print(f"{Colors.Y}{'='*60}{Colors.RST}")
	print()
	print("  ZipRex is intended ONLY for recovering passwords of ZIP")
	print("  archives that YOU OWN and have forgotten the password for.")
	print()
	print("  Using this tool on files you do not own or without")
	print("  proper authorization is illegal and unethical.")
	print()
	print("  By continuing you confirm that:")
	print("    1. The ZIP file belongs to you")
	print("    2. You have legal right to recover its password")
	print("    3. You will not use ZipRex for any malicious purpose")
	print()
	print(f"{Colors.Y}{'='*60}{Colors.RST}")
	print()
	ans = ask("Type 'I OWN THIS FILE' to continue: ")
	if ans.strip().upper() == "I OWN THIS FILE":
		cfg["disclaimer_accepted"] = True
		save_config(cfg)
		success("Disclaimer accepted. Welcome to ZipRex.")
		time.sleep(1.2)
		return True
	error("Disclaimer not accepted. Exiting.")
	sys.exit(0)

def check_for_updates(silent=False):
	if requests is None:
		if not silent:
			warning("requests not installed. Skipping update check.")
		return
	try:
		url = f"{GITHUB_RAW}/VERSION"
		r = requests.get(url, timeout=5)
		if r.status_code == 200:
			remote = r.text.strip()
			if remote != VERSION:
				if not silent:
					warning(f"New version available: {remote} (you have {VERSION})")
					ans = ask("Update now? (y/n): ").lower()
					if ans == "y":
						update_self()
				else:
					return remote
			else:
				if not silent:
					success(f"You are on the latest version ({VERSION})")
	except Exception:
		if not silent:
			warning("Could not check for updates.")
	return None

def update_self():
	if requests is None:
		error("requests required for auto-update.")
		return
	try:
		info("Downloading latest ziprex.py ...")
		r = requests.get(f"{GITHUB_RAW}/ziprex.py", timeout=30)
		if r.status_code == 200:
			with open(__file__, "w", encoding="utf-8") as f:
				f.write(r.text)
			success("Updated successfully. Please restart ZipRex.")
			sys.exit(0)
		else:
			error("Update failed.")
	except Exception as e:
		error(f"Update error: {e}")

def detect_encryption(zip_path):
	try:
		with pyzipper.AESZipFile(zip_path, "r") as zf:
			info_list = zf.infolist()
			if not info_list:
				return "empty", None
			encrypted = False
			aes = False
			for info in info_list:
				if info.flag_bits & 0x1:
					encrypted = True
				if info.flag_bits & 0x40 or getattr(info, "compress_type", 0) == 99:
					aes = True
			if not encrypted:
				return "none", None
			if aes:
				return "AES", info_list
			return "ZipCrypto", info_list
	except Exception as e:
		try:
			import zipfile
			with zipfile.ZipFile(zip_path, "r") as zf:
				info_list = zf.infolist()
				encrypted = any(i.flag_bits & 0x1 for i in info_list)
				if not encrypted:
					return "none", None
				return "ZipCrypto", info_list
		except Exception as e2:
			return "error", str(e2)

def test_password(zip_path, password, enc_type="AES"):
	pwd = password.encode("utf-8", errors="ignore") if isinstance(password, str) else password
	try:
		with pyzipper.AESZipFile(zip_path, "r") as zf:
			zf.setpassword(pwd)
			for info in zf.infolist():
				if info.flag_bits & 0x1:
					zf.read(info.filename)
					return True
			return True
	except Exception:
		return False

def save_found(password, zip_path):
	ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
	line = f"[{ts}] {zip_path} => {password}\n"
	with open(FOUND_FILE, "a", encoding="utf-8") as f:
		f.write(line)
	success(f"Password saved to {FOUND_FILE}")

def save_state(state):
	with open(STATE_FILE, "w") as f:
		json.dump(state, f, indent=2)

def load_state():
	if os.path.exists(STATE_FILE):
		try:
			with open(STATE_FILE, "r") as f:
				return json.load(f)
		except Exception:
			pass
	return None

def clear_state():
	if os.path.exists(STATE_FILE):
		os.remove(STATE_FILE)

class AttackEngine:
	def __init__(self, zip_path, enc_type):
		self.zip_path = zip_path
		self.enc_type = enc_type
		self.tried = 0
		self.start_time = None
		self.found = None
		self.paused = False
		self.stop_requested = False
		self.last_pwd = None
		self.total = 0

	def _update_stats(self):
		elapsed = time.time() - self.start_time if self.start_time else 0
		rate = self.tried / elapsed if elapsed > 0 else 0
		eta = (self.total - self.tried) / rate if rate > 0 and self.total > 0 else 0
		return elapsed, rate, eta

	def _print_progress(self, current_pwd=""):
		elapsed, rate, eta = self._update_stats()
		eta_str = str(timedelta(seconds=int(eta))) if eta > 0 else "--:--:--"
		print(f"\r{Colors.C}[*]{Colors.RST} Tried: {Colors.Y}{self.tried:,}{Colors.RST} | "
			  f"Speed: {Colors.G}{rate:.1f}/s{Colors.RST} | "
			  f"ETA: {Colors.M}{eta_str}{Colors.RST} | "
			  f"Last: {Colors.W}{current_pwd[:30]}{Colors.RST}   ", end="", flush=True)

	def _on_found(self, password):
		self.found = password
		print()
		success(f"PASSWORD FOUND: {Colors.BR}{Colors.G}{password}{Colors.RST}")
		save_found(password, self.zip_path)
		clear_state()
		return True

	def run_generator(self, generator, total=0, resume_from=None, state_extra=None):
		self.total = total
		self.start_time = time.time()
		self.tried = 0
		skipping = resume_from is not None
		state_extra = state_extra or {}

		def handle_sig(sig, frame):
			self.stop_requested = True
			print()
			warning("Interrupt received. Saving state...")

		old_handler = signal.signal(signal.SIGINT, handle_sig)

		try:
			for pwd in generator:
				if self.stop_requested:
					state = {
						"zip_path": self.zip_path,
						"enc_type": self.enc_type,
						"tried": self.tried,
						"last_pwd": self.last_pwd,
						"mode": state_extra.get("mode", "unknown"),
						"extra": state_extra
					}
					save_state(state)
					info(f"State saved. Resume later with option 11.")
					return None
				if skipping:
					if pwd == resume_from:
						skipping = False
					self.tried += 1
					continue
				self.last_pwd = pwd
				self.tried += 1
				if self.tried % 50 == 0 or self.tried == 1:
					self._print_progress(pwd)
				if test_password(self.zip_path, pwd, self.enc_type):
					self._on_found(pwd)
					return pwd
			print()
			warning("Password not found in this attack.")
			return None
		finally:
			signal.signal(signal.SIGINT, old_handler)

def wordlist_attack(engine, wordlist_path, resume_from=None):
	if not os.path.isfile(wordlist_path):
		error(f"Wordlist not found: {wordlist_path}")
		return None
	def gen():
		with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
			for line in f:
				pwd = line.strip()
				if pwd:
					yield pwd
	total = 0
	with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
		total = sum(1 for _ in f)
	info(f"Loaded wordlist: {total:,} passwords")
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "wordlist", "path": wordlist_path})

def common_then_deeper(engine, wordlist_path=None):
	info("Trying most common passwords first...")
	def gen_common():
		for p in COMMON_PASSWORDS:
			yield p
	found = engine.run_generator(gen_common(), total=len(COMMON_PASSWORDS),
								 state_extra={"mode": "common"})
	if found:
		return found
	if wordlist_path and os.path.isfile(wordlist_path):
		info("Continuing with full wordlist...")
		return wordlist_attack(engine, wordlist_path)
	return None

def digit_bruteforce(engine, length, resume_from=None):
	total = 10 ** length
	info(f"Brute-forcing {length}-digit numbers (000... to 999...) total {total:,}")
	def gen():
		for i in range(total):
			yield str(i).zfill(length)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "digits", "length": length})

def letter_bruteforce(engine, length, case="both", resume_from=None):
	if case == "lower":
		charset = string.ascii_lowercase
	elif case == "upper":
		charset = string.ascii_uppercase
	else:
		charset = string.ascii_letters
	total = len(charset) ** length
	info(f"Letter brute-force length={length} charset={len(charset)} total={total:,}")
	def gen():
		for combo in itertools.product(charset, repeat=length):
			yield "".join(combo)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "letters", "length": length, "case": case})

def date_attack(engine, year_start, year_end, resume_from=None):
	formats = []
	info(f"Generating dates from {year_start} to {year_end}...")
	for y in range(year_start, year_end + 1):
		formats.append(str(y))
		formats.append(f"{y}0101")
		formats.append(f"0101{y}")
		for m in range(1, 13):
			for d in range(1, 32):
				try:
					datetime(y, m, d)
				except ValueError:
					continue
				dd = f"{d:02d}"
				mm = f"{m:02d}"
				formats.append(f"{dd}{mm}{y}")
				formats.append(f"{mm}{dd}{y}")
				formats.append(f"{y}{mm}{dd}")
				formats.append(f"{dd}-{mm}-{y}")
				formats.append(f"{y}-{mm}-{dd}")
				formats.append(f"{dd}/{mm}/{y}")
				formats.append(f"{mm}/{dd}/{y}")
	total = len(formats)
	info(f"Total date candidates: {total:,}")
	def gen():
		for f in formats:
			yield f
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "dates", "ys": year_start, "ye": year_end})

def pattern_attack(engine, pattern, resume_from=None):
	info(f"Pattern attack: {pattern}")
	parts = []
	i = 0
	while i < len(pattern):
		c = pattern[i]
		if c == "?":
			if i + 1 < len(pattern):
				t = pattern[i+1]
				if t == "d":
					parts.append(string.digits)
					i += 2
					continue
				elif t == "l":
					parts.append(string.ascii_lowercase)
					i += 2
					continue
				elif t == "u":
					parts.append(string.ascii_uppercase)
					i += 2
					continue
				elif t == "a":
					parts.append(string.ascii_letters)
					i += 2
					continue
				elif t == "s":
					parts.append(string.punctuation)
					i += 2
					continue
			parts.append(string.ascii_letters + string.digits)
			i += 1
		else:
			parts.append([c])
			i += 1
	total = 1
	for p in parts:
		total *= len(p)
	info(f"Total pattern candidates: {total:,}")
	def gen():
		for combo in itertools.product(*parts):
			yield "".join(combo)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "pattern", "pattern": pattern})

def letter_digit_combo(engine, style, length_letters, length_digits, resume_from=None):
	letters = string.ascii_lowercase
	digits = string.digits
	total = (len(letters) ** length_letters) * (10 ** length_digits)
	info(f"Letter+Digit combo style={style} L={length_letters} D={length_digits} total={total:,}")
	def gen():
		if style == "letter_digit":
			for lc in itertools.product(letters, repeat=length_letters):
				for dc in itertools.product(digits, repeat=length_digits):
					yield "".join(lc) + "".join(dc)
		elif style == "digit_letter":
			for dc in itertools.product(digits, repeat=length_digits):
				for lc in itertools.product(letters, repeat=length_letters):
					yield "".join(dc) + "".join(lc)
		elif style == "mixed":
			for lc in itertools.product(letters, repeat=length_letters):
				for dc in itertools.product(digits, repeat=length_digits):
					yield "".join(lc) + "".join(dc)
					yield "".join(dc) + "".join(lc)
	return engine.run_generator(gen(), total=total if style != "mixed" else total * 2,
								resume_from=resume_from,
								state_extra={"mode": "let_dig", "style": style,
											 "ll": length_letters, "ld": length_digits})

def name_year_combo(engine, name, year_start, year_end, resume_from=None):
	candidates = []
	name_variants = [name, name.lower(), name.upper(), name.capitalize()]
	separators = ["", "_", "-", "@", ".", " "]
	for y in range(year_start, year_end + 1):
		for nv in name_variants:
			for sep in separators:
				candidates.append(f"{nv}{sep}{y}")
				candidates.append(f"{y}{sep}{nv}")
			candidates.append(f"{nv}{y}")
			candidates.append(f"{y}{nv}")
			for m in range(1, 13):
				for d in [1, 15]:
					dd = f"{d:02d}"
					mm = f"{m:02d}"
					candidates.append(f"{nv}{dd}{mm}{y}")
					candidates.append(f"{nv}{y}{mm}{dd}")
					candidates.append(f"{dd}{mm}{y}{nv}")
	candidates = list(dict.fromkeys(candidates))
	total = len(candidates)
	info(f"Name+Year candidates for '{name}': {total:,}")
	def gen():
		for c in candidates:
			yield c
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "name_year", "name": name,
											 "ys": year_start, "ye": year_end})

def hybrid_wordlist(engine, wordlist_path, append_digits=2, symbols=False, resume_from=None):
	if not os.path.isfile(wordlist_path):
		error("Wordlist not found.")
		return None
	base = []
	with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
		for line in f:
			w = line.strip()
			if w:
				base.append(w)
	suffixes = [""]
	if append_digits > 0:
		for i in range(10 ** append_digits):
			suffixes.append(str(i).zfill(append_digits))
	if symbols:
		for s in ["!", "@", "#", "$", "123", "!", "!!"]:
			suffixes.append(s)
	total = len(base) * len(suffixes)
	info(f"Hybrid wordlist: {len(base)} words x {len(suffixes)} suffixes = {total:,}")
	def gen():
		for w in base:
			for s in suffixes:
				yield w + s
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "hybrid", "path": wordlist_path,
											 "digits": append_digits, "symbols": symbols})

def generate_wordlist_from_hints(hints, output_path="generated_wordlist.txt"):
	words = set()
	for h in hints:
		h = h.strip()
		if not h:
			continue
		words.add(h)
		words.add(h.lower())
		words.add(h.upper())
		words.add(h.capitalize())
		words.add(h[::-1])
		for y in range(1990, 2031):
			words.add(f"{h}{y}")
			words.add(f"{y}{h}")
			words.add(f"{h}_{y}")
			words.add(f"{h}@{y}")
		for n in range(0, 100):
			words.add(f"{h}{n}")
			words.add(f"{h}{n:02d}")
	words = sorted(words)
	with open(output_path, "w", encoding="utf-8") as f:
		for w in words:
			f.write(w + "\n")
	success(f"Generated {len(words)} passwords -> {output_path}")
	return output_path

def resume_attack(engine):
	state = load_state()
	if not state:
		error("No saved state found.")
		return None
	info(f"Resuming from state: mode={state.get('mode')} tried={state.get('tried')}")
	mode = state.get("mode")
	extra = state.get("extra", {})
	last = state.get("last_pwd")
	if mode == "wordlist":
		return wordlist_attack(engine, extra.get("path"), resume_from=last)
	elif mode == "digits":
		return digit_bruteforce(engine, extra.get("length"), resume_from=last)
	elif mode == "letters":
		return letter_bruteforce(engine, extra.get("length"), extra.get("case", "both"), resume_from=last)
	elif mode == "dates":
		return date_attack(engine, extra.get("ys"), extra.get("ye"), resume_from=last)
	elif mode == "pattern":
		return pattern_attack(engine, extra.get("pattern"), resume_from=last)
	elif mode == "let_dig":
		return letter_digit_combo(engine, extra.get("style"), extra.get("ll"), extra.get("ld"), resume_from=last)
	elif mode == "name_year":
		return name_year_combo(engine, extra.get("name"), extra.get("ys"), extra.get("ye"), resume_from=last)
	elif mode == "hybrid":
		return hybrid_wordlist(engine, extra.get("path"), extra.get("digits", 2),
							   extra.get("symbols", False), resume_from=last)
	elif mode == "common":
		return common_then_deeper(engine)
	else:
		error(f"Unknown mode in state: {mode}")
		return None

def main_menu():
	while True:
		print_banner()
		print(f"{Colors.C}{'='*50}{Colors.RST}")
		print(f"  {Colors.BR}MAIN MENU{Colors.RST}")
		print(f"{Colors.C}{'='*50}{Colors.RST}")
		print(f"  {Colors.G}1.{Colors.RST}  Wordlist Attack")
		print(f"  {Colors.G}2.{Colors.RST}  Common Passwords → Deeper")
		print(f"  {Colors.G}3.{Colors.RST}  Digit Brute-Force (by length)")
		print(f"  {Colors.G}4.{Colors.RST}  Letter Brute-Force")
		print(f"  {Colors.G}5.{Colors.RST}  Date Attack")
		print(f"  {Colors.G}6.{Colors.RST}  Pattern Attack (?d ?l ?u ?a ?s)")
		print(f"  {Colors.G}7.{Colors.RST}  Letter + Digit Combos")
		print(f"  {Colors.G}8.{Colors.RST}  Name + Year Combos")
		print(f"  {Colors.G}9.{Colors.RST}  Hybrid Wordlist (words + numbers/symbols)")
		print(f"  {Colors.G}10.{Colors.RST} Generate Wordlist from Hints")
		print(f"  {Colors.G}11.{Colors.RST} Resume Previous Attack")
		print(f"  {Colors.G}12.{Colors.RST} Check for Updates")
		print(f"  {Colors.G}13.{Colors.RST} About / Help")
		print(f"  {Colors.G}0.{Colors.RST}  Exit")
		print(f"{Colors.C}{'='*50}{Colors.RST}")
		choice = ask("Select option: ")
		if choice == "0":
			info("Goodbye.")
			sys.exit(0)
		elif choice == "12":
			check_for_updates()
			ask("Press Enter to continue...")
			continue
		elif choice == "13":
			show_about()
			ask("Press Enter to continue...")
			continue
		elif choice == "10":
			hints = ask("Enter hints separated by comma (name,year,pet...): ")
			hint_list = [h.strip() for h in hints.split(",") if h.strip()]
			if hint_list:
				out = ask("Output file [generated_wordlist.txt]: ") or "generated_wordlist.txt"
				generate_wordlist_from_hints(hint_list, out)
			ask("Press Enter to continue...")
			continue

		zip_path = ask("Path to ZIP file: ").strip().strip('"').strip("'")
		if not os.path.isfile(zip_path):
			error("File not found.")
			ask("Press Enter...")
			continue

		enc, info_list = detect_encryption(zip_path)
		if enc == "none":
			success("This ZIP is NOT password protected.")
			ask("Press Enter...")
			continue
		elif enc == "error":
			error(f"Could not open ZIP: {info_list}")
			ask("Press Enter...")
			continue
		elif enc == "empty":
			warning("ZIP appears empty.")
			ask("Press Enter...")
			continue

		info(f"Encryption detected: {Colors.Y}{enc}{Colors.RST}")
		engine = AttackEngine(zip_path, enc)

		if choice == "1":
			wl = ask("Wordlist path: ").strip().strip('"').strip("'")
			wordlist_attack(engine, wl)
		elif choice == "2":
			wl = ask("Optional deeper wordlist (Enter to skip): ").strip().strip('"').strip("'")
			common_then_deeper(engine, wl if wl else None)
		elif choice == "3":
			try:
				length = int(ask("Digit length (e.g. 4 for 0000-9999): "))
				if length < 1 or length > 10:
					error("Length must be 1-10")
				else:
					digit_bruteforce(engine, length)
			except ValueError:
				error("Invalid number")
		elif choice == "4":
			try:
				length = int(ask("Letter length: "))
				case = ask("Case (lower/upper/both) [both]: ").lower() or "both"
				if case not in ("lower", "upper", "both"):
					case = "both"
				letter_bruteforce(engine, length, case)
			except ValueError:
				error("Invalid number")
		elif choice == "5":
			try:
				ys = int(ask("Start year (e.g. 2000): "))
				ye = int(ask("End year (e.g. 2026): "))
				date_attack(engine, ys, ye)
			except ValueError:
				error("Invalid year")
		elif choice == "6":
			print("  Pattern help:")
			print("    ?d = digit, ?l = lower, ?u = upper, ?a = letter, ?s = symbol")
			print("    Example: ?l?l?l?d?d?d  → aaa000 to zzz999")
			print("    Example: pass?d?d     → pass00 to pass99")
			pat = ask("Enter pattern: ")
			if pat:
				pattern_attack(engine, pat)
		elif choice == "7":
			style = ask("Style (letter_digit / digit_letter / mixed) [letter_digit]: ") or "letter_digit"
			try:
				ll = int(ask("Letter count: "))
				ld = int(ask("Digit count: "))
				letter_digit_combo(engine, style, ll, ld)
			except ValueError:
				error("Invalid numbers")
		elif choice == "8":
			name = ask("Name / base word: ")
			try:
				ys = int(ask("Start year: "))
				ye = int(ask("End year: "))
				name_year_combo(engine, name, ys, ye)
			except ValueError:
				error("Invalid year")
		elif choice == "9":
			wl = ask("Wordlist path: ").strip().strip('"').strip("'")
			try:
				digs = int(ask("Append digit length [2]: ") or "2")
			except ValueError:
				digs = 2
			sym = ask("Also append common symbols? (y/n) [n]: ").lower() == "y"
			hybrid_wordlist(engine, wl, digs, sym)
		elif choice == "11":
			resume_attack(engine)
		else:
			error("Invalid option")
		ask("\nPress Enter to return to menu...")

def show_about():
	print_banner()
	print(f"{Colors.C}{'='*50}{Colors.RST}")
	print(f"  {Colors.BR}ABOUT ZipRex{Colors.RST}")
	print(f"{Colors.C}{'='*50}{Colors.RST}")
	print(f"  Tool     : {TOOL_NAME}")
	print(f"  Version  : {VERSION}")
	print(f"  Author   : {AUTHOR}")
	print(f"  Tagline  : Forgot it? ZipRex gets it back.")
	print()
	print("  Features:")
	print("    • Wordlist / Dictionary attack")
	print("    • Common passwords first")
	print("    • Digit & Letter brute-force")
	print("    • Date range attack")
	print("    • Pattern / Mask attack")
	print("    • Letter+Digit combinations")
	print("    • Name + Year combinations")
	print("    • Hybrid wordlist mutations")
	print("    • Pause & Resume support")
	print("    • Live speed / ETA display")
	print("    • Encryption type detection")
	print("    • Wordlist generator from hints")
	print("    • Auto-update from GitHub")
	print()
	print("  Supported: ZipCrypto & AES encrypted ZIPs")
	print("  Platforms: Linux, Termux, macOS, Windows")
	print()
	print(f"  GitHub: https://github.com/{GITHUB_REPO}")
	print(f"{Colors.C}{'='*50}{Colors.RST}")

def main():
	if len(sys.argv) > 1 and sys.argv[1] in ("-v", "--version"):
		print(f"{TOOL_NAME} v{VERSION} by {AUTHOR}")
		sys.exit(0)
	check_disclaimer()
	check_for_updates(silent=True)
	try:
		main_menu()
	except KeyboardInterrupt:
		print()
		warning("Interrupted. Exiting.")
		sys.exit(0)

if __name__ == "__main__":
	main()
