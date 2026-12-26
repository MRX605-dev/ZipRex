import os
import sys
from ..constants import VERSION, AUTHOR, TOOL_NAME, GITHUB_REPO
from ..core import AttackEngine, detect_encryption
from ..attacks import (
	wordlist_attack, common_then_deeper, hybrid_wordlist,
	digit_bruteforce, letter_bruteforce, letter_digit_combo,
	pattern_attack, date_attack, name_year_combo, resume_attack
)
from ..utils.update import check_for_updates
from ..utils.wordlist_gen import generate_wordlist_from_hints
from .banner import print_banner
from .colors import Colors, info, success, warning, error, ask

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
