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
from ..ui.colors import Colors, warning, info

_worker_zip_path = None
_worker_names = None
_worker_counter = None
_COUNT_BATCH = 20

MODE_LABELS = {
	"digits": "Digit Brute-Force",
	"letters": "Letter Brute-Force",
	"let_dig": "Letter + Digit",
	"dates": "Date Attack",
	"pattern": "Pattern Attack",
	"name_year": "Name + Year",
	"wordlist": "Wordlist Attack",
	"hybrid": "Hybrid Wordlist",
	"common": "Common Passwords",
}

def _mode_summary(extra):
	extra = extra or {}
	mode = extra.get("mode", "unknown")
	label = MODE_LABELS.get(mode, mode)
	detail = ""
	if mode == "digits":
		detail = f"length={extra.get('length')}  order={extra.get('order')}"
	elif mode == "letters":
		detail = f"length={extra.get('length')}  case={extra.get('case')}  order={extra.get('order')}"
	elif mode == "let_dig":
		detail = f"{extra.get('style')}  L={extra.get('ll')} D={extra.get('ld')}  case={extra.get('case')}  order={extra.get('order')}"
	elif mode == "dates":
		detail = f"{extra.get('ys')} -> {extra.get('ye')}"
	elif mode == "name_year":
		detail = f"{extra.get('name')}  ·  {extra.get('ys')}-{extra.get('ye')}"
	elif mode == "pattern":
		detail = f"{extra.get('pattern')}"
	elif mode == "wordlist":
		path = extra.get("path")
		detail = os.path.basename(path) if path else ""
	elif mode == "hybrid":
		path = extra.get("path")
		detail = f"{os.path.basename(path) if path else ''}  +digits={extra.get('digits')}"
	return label, detail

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

def _clear_line():
	sys.stdout.write("\r\x1b[2K")
	sys.stdout.flush()

def _fit(text, max_len=50):
	if len(text) <= max_len:
		return text
	return text[:max(0, max_len - 3)] + "..."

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
		self.state_extra = {}

	def _stats(self):
		elapsed = time.time() - self.start_time if self.start_time else 0
		rate = self.tried / elapsed if elapsed > 0 else 0
		eta = (self.total - self.tried) / rate if rate > 0 and self.total > 0 else 0
		return elapsed, rate, eta

	def _build_progress_line(self, current_pwd):
		_, rate, eta = self._stats()
		eta_str = str(timedelta(seconds=int(eta))) if eta > 0 else "--:--:--"
		frac = min(1.0, self.tried / self.total) if self.total and self.total > 0 else 0.0
		bar_width = 10
		filled = int(frac * bar_width)
		bar_plain = "█" * filled + "░" * (bar_width - filled)
		bar_colored = f"{Colors.C}{'█' * filled}{Colors.RST}{Colors.BR}{'░' * (bar_width - filled)}{Colors.RST}"
		pct_str = f"{frac * 100:5.1f}%" if self.total else "  -- %"
		core_plain = f"[{bar_plain}] {pct_str}"
		core_colored = f"[{bar_colored}] {Colors.Y}{pct_str}{Colors.RST}"
		optional = [
			(f"{self.tried:,}", f"{Colors.G}{self.tried:,}{Colors.RST}"),
			(f"{rate:,.0f}/s", f"{Colors.C}{rate:,.0f}/s{Colors.RST}"),
			(f"w{self.workers}", f"{Colors.M}w{self.workers}{Colors.RST}"),
			(f"eta {eta_str}", f"{Colors.W}eta {eta_str}{Colors.RST}"),
		]
		if current_pwd:
			optional.append((current_pwd, f"{Colors.BR}{current_pwd}{Colors.RST}"))
		width = shutil.get_terminal_size(fallback=(60, 20)).columns
		plain = core_plain
		colored = core_colored
		for p, c in optional:
			candidate = f"{plain}  {p}"
			if len(candidate) < width - 1:
				plain = candidate
				colored = f"{colored}  {c}"
			else:
				break
		pad = max(0, width - 1 - len(plain))
		return f"{colored}{' ' * pad}"

	def _print_progress(self, current_pwd=""):
		line = self._build_progress_line(current_pwd)
		sys.stdout.write(f"\r{line}")
		sys.stdout.flush()

	def _on_found(self, password):
		from ..ui.widgets import draw_box_top, draw_box_row, draw_box_divider, draw_box_bottom
		self.found = password
		_clear_line()
		elapsed, rate, _ = self._stats()
		label, detail = _mode_summary(self.state_extra)
		print()
		draw_box_top("PASSWORD RECOVERED", 52)
		draw_box_row(f"{Colors.BR}{Colors.G}Password : {_fit(password, 36)}{Colors.RST}", 52)
		draw_box_divider(52)
		draw_box_row(_fit(f"Target   : {os.path.basename(self.zip_path)}"), 52)
		draw_box_row(_fit(f"Mode     : {label}"), 52)
		if detail:
			draw_box_row(_fit(f"Details  : {detail}"), 52)
		tried_str = f"{self.tried:,}" + (f" / {self.total:,}" if self.total else "")
		draw_box_row(_fit(f"Tried    : {tried_str}"), 52)
		draw_box_row(_fit(f"Time     : {str(timedelta(seconds=int(elapsed)))}"), 52)
		draw_box_row(_fit(f"Speed    : {rate:,.0f}/s avg"), 52)
		draw_box_row(_fit(f"Workers  : {self.workers}"), 52)
		draw_box_bottom(52)
		print()
		save_found(password, self.zip_path)
		clear_state()
		return True

	def run_generator(self, generator, total=0, resume_from=None, state_extra=None, chunk_size=None):
		self.total = total
		self.start_time = time.time()
		self.tried = 0
		self.state_extra = state_extra or {}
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
						"mode": self.state_extra.get("mode", "unknown"),
						"extra": self.state_extra
					}
					save_state(state)
					_clear_line()
					warning("Interrupt received. State saved.")
					info("Resume later with option 11.")
					return None
			stop_display.set()
			display_thread.join(timeout=1)
			self.tried = shared_counter.value
			pool.close()
			pool.join()
			_clear_line()
			warning("Password not found in this attack.")
			return None
		finally:
			signal.signal(signal.SIGINT, old_handler)
