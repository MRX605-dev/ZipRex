import os
from ..ui.colors import info, error
from ..constants import COMMON_PASSWORDS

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
	try:
		from ..core.state import load_extra_commons
		extras = load_extra_commons()
	except Exception:
		extras = []
	combined = list(dict.fromkeys(list(COMMON_PASSWORDS) + extras))
	def gen_common():
		for p in combined:
			yield p
	found = engine.run_generator(gen_common(), total=len(combined),
								 state_extra={"mode": "common"})
	if found:
		return found
	if wordlist_path and os.path.isfile(wordlist_path):
		info("Continuing with full wordlist...")
		return wordlist_attack(engine, wordlist_path)
	return None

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
