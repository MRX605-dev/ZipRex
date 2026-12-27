import os
import sys
import time
import shutil
import signal
import threading
import multiprocessing
from datetime import timedelta
import pyzipper
from .state import save_state, clear_state, save_found
from ..ui.colors import Colors, success, warning, info

_worker_zip_path = None
_worker_names = None
_worker_counter = None
_COUNT_BATCH = 20

def _init_worker(zip_path, counter):
	global _worker_zip_path, _worker_names, _worker_counter
	_worker_zip_path = zip_path
	_worker_counter = counter
	with pyzipper.AESZipFile(zip_path, "r") as zf:
		_worker_names = [i.filename for i in zf.infolist() if i.flag_bits & 0x1]
		if not _worker_names:
			_worker_names = [zf.infolist()[0].filename] if zf.infolist() else []

def _flush_counter(n):
	if n and _worker_counter is not None:
		with _worker_counter.get_lock():
			_worker_counter.value += n

def _test_chunk(passwords):
	global _worker_zip_path, _worker_names
	tested = 0
	since_flush = 0
	last = passwords[-1] if passwords else None
	try:
		with pyzipper.AESZipFile(_worker_zip_path, "r") as zf:
			for pwd in passwords:
				tested += 1
				since_flush += 1
				if since_flush >= _COUNT_BATCH:
					_flush_counter(since_flush)
					since_flush = 0
				raw = pwd.encode("utf-8", errors="ignore")
				zf.setpassword(raw)
				try:
					for name in _worker_names:
						zf.read(name)
					_flush_counter(since_flush)
					return pwd, tested, last
				except Exception:
					continue
	except Exception:
		pass
	_flush_counter(since_flush)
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

def _strip_ansi(text):
	out = text
	for code in ("\033[0m", "\033[1m", str(Colors.C), str(Colors.G), str(Colors.Y),
				str(Colors.M), str(Colors.W), str(Colors.RD), str(Colors.BR), str(Colors.RST)):
		out = out.replace(code, "")
	return out

class AttackEngine:
	def __init__(self, zip_path, enc_type, workers=None):
		self.zip_path = zip_path
		self.enc_type = enc_type
		self.workers = workers or max(1, (os.cpu_count() or 2))
		self.tried = 0
		self.start_time = None
		self.found = None
		self.stop_requested = False
		self.last_pwd = None
		self.total = 0

	def _stats(self):
		elapsed = time.time() - self.start_time if self.start_time else 0
		rate = self.tried / elapsed if elapsed > 0 else 0
		eta = (self.total - self.tried) / rate if rate > 0 and self.total > 0 else 0
		return elapsed, rate, eta

	def _print_progress(self, current_pwd=""):
		_, rate, eta = self._stats()
		eta_str = str(timedelta(seconds=int(eta))) if eta > 0 else "--:--:--"
		if self.total and self.total > 0:
			pct = min(100.0, (self.tried / self.total) * 100)
			pct_str = f"{pct:5.1f}%"
		else:
			pct_str = "  -- %"
		segs_colored = [
			f"{Colors.Y}{pct_str}{Colors.RST}",
			f"{Colors.G}{self.tried:,}{Colors.RST}",
			f"{Colors.C}{rate:,.0f}/s{Colors.RST}",
			f"{Colors.M}w{self.workers}{Colors.RST}",
			f"{Colors.W}eta {eta_str}{Colors.RST}",
		]
		segs_plain = [pct_str, f"{self.tried:,}", f"{rate:,.0f}/s", f"w{self.workers}", f"eta {eta_str}"]
		line_colored = "  ".join(segs_colored)
		line_plain = "  ".join(segs_plain)
		width = shutil.get_terminal_size(fallback=(60, 20)).columns
		if current_pwd:
			candidate = f"{line_plain}  {current_pwd}"
			if len(candidate) < width - 1:
				line_colored = f"{line_colored}  {Colors.BR}{current_pwd}{Colors.RST}"
				line_plain = candidate
		pad = max(0, width - 1 - len(line_plain))
		sys.stdout.write(f"\r{line_colored}{' ' * pad}")
		sys.stdout.flush()

	def _on_found(self, password):
		self.found = password
		print()
		print(f"\n  {Colors.G}{Colors.BR}PASSWORD RECOVERED{Colors.RST}")
		print(f"  {Colors.BR}{Colors.G}{password}{Colors.RST}\n")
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

		shared_counter = multiprocessing.Value("L", 0)
		stop_display = threading.Event()

		def display_loop():
			while not stop_display.is_set():
				self.tried = shared_counter.value
				self._print_progress(self.last_pwd or "")
				time.sleep(0.15)

		def handle_sig(sig, frame):
			self.stop_requested = True
			print()
			warning("Interrupt received. Saving state...")

		old_handler = signal.signal(signal.SIGINT, handle_sig)
		pool = multiprocessing.Pool(self.workers, initializer=_init_worker, initargs=(self.zip_path, shared_counter))
		display_thread = threading.Thread(target=display_loop, daemon=True)
		print()
		display_thread.start()
		try:
			for found, count, last_pwd in pool.imap(_test_chunk, chunks):
				if last_pwd is not None:
					self.last_pwd = last_pwd
				if found:
					stop_display.set()
					display_thread.join(timeout=1)
					self.tried = shared_counter.value
					self._print_progress(self.last_pwd or "")
					pool.terminate()
					pool.join()
					self._on_found(found)
					return found
				if self.stop_requested:
					stop_display.set()
					display_thread.join(timeout=1)
					self.tried = shared_counter.value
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
					print()
					info("State saved. Resume later with option 11.")
					return None
			stop_display.set()
			display_thread.join(timeout=1)
			self.tried = shared_counter.value
			pool.close()
			pool.join()
			self._print_progress(self.last_pwd or "")
			print()
			warning("Password not found in this attack.")
			return None
		finally:
			signal.signal(signal.SIGINT, old_handler)
