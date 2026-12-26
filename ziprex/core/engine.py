import os
import time
import signal
import multiprocessing
from datetime import timedelta
import pyzipper
from .state import save_state, clear_state, save_found
from ..ui.colors import Colors, success, warning, info

_worker_zip_path = None
_worker_names = None

def _init_worker(zip_path):
	global _worker_zip_path, _worker_names
	_worker_zip_path = zip_path
	with pyzipper.AESZipFile(zip_path, "r") as zf:
		_worker_names = [i.filename for i in zf.infolist() if i.flag_bits & 0x1]
		if not _worker_names:
			_worker_names = [zf.infolist()[0].filename] if zf.infolist() else []

def _test_chunk(passwords):
	global _worker_zip_path, _worker_names
	tested = 0
	last = passwords[-1] if passwords else None
	try:
		with pyzipper.AESZipFile(_worker_zip_path, "r") as zf:
			for pwd in passwords:
				tested += 1
				raw = pwd.encode("utf-8", errors="ignore")
				zf.setpassword(raw)
				try:
					for name in _worker_names:
						zf.read(name)
					return pwd, tested, last
				except Exception:
					continue
	except Exception:
		pass
	return None, tested, last

def _chunked(generator, chunk_size, resume_from=None):
	skipping = resume_from is not None
	buf = []
	for pwd in generator:
		if skipping:
			if pwd == resume_from:
				skipping = False
			continue
		buf.append(pwd)
		if len(buf) >= chunk_size:
			yield buf
			buf = []
	if buf:
		yield buf

def _auto_chunk(total, workers):
	if not total or total <= 0:
		return 500
	target_chunks = max(workers * 24, 24)
	size = max(25, min(5000, total // target_chunks or 1))
	return size

class AttackEngine:
	def __init__(self, zip_path, enc_type, workers=None):
		self.zip_path = zip_path
		self.enc_type = enc_type
		self.workers = workers or max(1, (os.cpu_count() or 2))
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

	def _bar(self, width=22):
		if not self.total or self.total <= 0:
			return "·" * width
		frac = min(1.0, self.tried / self.total)
		filled = int(frac * width)
		return "█" * filled + "░" * (width - filled)

	def _print_progress(self, current_pwd=""):
		elapsed, rate, eta = self._update_stats()
		eta_str = str(timedelta(seconds=int(eta))) if eta > 0 else "--:--:--"
		total = self.total
		if total and total > 0:
			p = min(100.0, (self.tried / total) * 100)
			pct = f"{p:5.1f}%"
		else:
			pct = "  -  "
		pwd_show = (current_pwd[:16] + "...") if len(current_pwd) > 16 else current_pwd
		print(
			f"\r{Colors.C}{Colors.BR}[{Colors.RST}{Colors.Y}{pct}{Colors.RST}{Colors.C}]{Colors.RST} "
			f"{Colors.M}{self._bar()}{Colors.RST} "
			f"{Colors.Y}{self.tried:>10,}{Colors.RST}  "
			f"{Colors.G}{rate:>9.1f}/s{Colors.RST}  "
			f"{Colors.C}w{self.workers}{Colors.RST}  "
			f"{Colors.M}{eta_str:<10}{Colors.RST}  "
			f"{Colors.W}{pwd_show:<19}{Colors.RST}   ",
			end="", flush=True
		)

	def _on_found(self, password):
		self.found = password
		print()
		print(f"\n  {Colors.G}{Colors.BR}{'=' * 50}{Colors.RST}")
		print(f"  {Colors.G}{Colors.BR}  PASSWORD RECOVERED{Colors.RST}")
		print(f"  {Colors.G}{Colors.BR}{'=' * 50}{Colors.RST}")
		print(f"  {Colors.BR}{Colors.G}  {password}{Colors.RST}")
		print(f"  {Colors.G}{Colors.BR}{'=' * 50}{Colors.RST}\n")
		save_found(password, self.zip_path)
		clear_state()
		return True

	def run_generator(self, generator, total=0, resume_from=None, state_extra=None, chunk_size=None):
		self.total = total
		self.start_time = time.time()
		self.tried = 0
		state_extra = state_extra or {}
		chunk_size = chunk_size or _auto_chunk(total, self.workers)
		chunks = _chunked(generator, chunk_size, resume_from)

		def handle_sig(sig, frame):
			self.stop_requested = True
			print()
			warning("Interrupt received. Saving state...")

		old_handler = signal.signal(signal.SIGINT, handle_sig)
		pool = multiprocessing.Pool(self.workers, initializer=_init_worker, initargs=(self.zip_path,))
		try:
			print(f"\n  {Colors.C}{Colors.BR}  %       PROGRESS                TRIED        SPEED     WORK  ETA         LAST{Colors.RST}")
			print(f"  {Colors.C}{'-' * 100}{Colors.RST}")
			for found, count, last_pwd in pool.imap(_test_chunk, chunks):
				self.tried += count
				if last_pwd is not None:
					self.last_pwd = last_pwd
				self._print_progress(self.last_pwd or "")
				if found:
					pool.terminate()
					pool.join()
					self._on_found(found)
					return found
				if self.stop_requested:
					pool.terminate()
					pool.join()
					state = {
						"zip_path": self.zip_path,
						"enc_type": self.enc_type,
						"tried": self.tried,
						"last_pwd": self.last_pwd,
						"mode": state_extra.get("mode", "unknown"),
						"extra": state_extra
					}
					save_state(state)
					info("State saved. Resume later with option 11.")
					return None
			pool.close()
			pool.join()
			print()
			print(f"  {Colors.C}{'-' * 100}{Colors.RST}")
			warning("Password not found in this attack.")
			return None
		finally:
			signal.signal(signal.SIGINT, old_handler)
