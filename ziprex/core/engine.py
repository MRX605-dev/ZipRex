import time
import signal
from datetime import timedelta
from .detector import test_password
from .state import save_state, clear_state, save_found
from ..ui.colors import Colors, success, warning, info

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
		total = self.total
		if total and total > 0:
			p = min(100.0, (self.tried / total) * 100)
			bar_len = 24
			filled = int(bar_len * p / 100)
			bar = "█" * filled + "░" * (bar_len - filled)
			pct = f"{p:5.1f}%"
		else:
			bar = "▸ cracking..."
			pct = "  —  "
		pwd_show = (current_pwd[:22] + "…") if len(current_pwd) > 22 else current_pwd
		print(
			f"\r{Colors.C}│{Colors.RST} {Colors.G}{bar}{Colors.RST} {Colors.Y}{pct}{Colors.RST} "
			f"│ {Colors.Y}{self.tried:,}{Colors.RST} │ {Colors.G}{rate:.1f}/s{Colors.RST} │ "
			f"{Colors.M}{eta_str}{Colors.RST} │ {Colors.W}{pwd_show:<22}{Colors.RST} {Colors.C}│{Colors.RST}   ",
			end="", flush=True
		)

	def _on_found(self, password):
		self.found = password
		print()
		print(f"\n  {Colors.G}{'═' * 50}{Colors.RST}")
		print(f"  {Colors.G}{Colors.BR}  ✓  PASSWORD FOUND{Colors.RST}")
		print(f"  {Colors.G}{'═' * 50}{Colors.RST}")
		print(f"  {Colors.BR}{Colors.G}  {password}{Colors.RST}")
		print(f"  {Colors.G}{'═' * 50}{Colors.RST}\n")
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
			print(f"\n  {Colors.C}┌{'─' * 62}┐{Colors.RST}")
			print(f"  {Colors.C}│{Colors.RST} {'BAR':^24}  {'%':>6} │ {'TRIED':>8} │ {'SPEED':>8} │ {'ETA':^10} │ {'LAST':^22} {Colors.C}│{Colors.RST}")
			print(f"  {Colors.C}├{'─' * 62}┤{Colors.RST}")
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
			print(f"  {Colors.C}└{'─' * 62}┘{Colors.RST}")
			warning("Password not found in this attack.")
			return None
		finally:
			signal.signal(signal.SIGINT, old_handler)

